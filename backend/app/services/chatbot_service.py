"""
Chatbot service using OpenAI API with crime context enrichment.
Answers questions about crime trends, patrol deployment, and safety analysis.
"""

from datetime import datetime, timedelta
from typing import Optional
from app.config import settings
from app.database import get_database

# Try to import openai, handle gracefully if not configured
try:
    from openai import AsyncOpenAI
    openai_client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY) if settings.OPENAI_API_KEY else None
except ImportError:
    openai_client = None


SYSTEM_PROMPT = """You are CrimeWatch AI, an intelligent crime analysis assistant for law enforcement and urban planners.
You have access to real-time crime statistics and prediction data. Use the provided context data to give accurate, actionable responses.

Your capabilities:
1. Analyze crime trends and patterns
2. Recommend patrol deployment based on predicted hotspots
3. Provide sector-specific crime analysis
4. Compare time periods and identify anomalies
5. Suggest resource allocation strategies

Always be professional, data-driven, and cite specific numbers from the context when available.
If you don't have specific data for a query, acknowledge it and provide general guidance.
Format responses with clear sections and bullet points for readability."""


async def _get_crime_context(query: str) -> dict:
    """Fetch relevant crime statistics to enrich chatbot responses."""
    db = get_database()
    if db is None:
        return {"error": "Database not available"}

    now = datetime.utcnow()
    context = {}

    try:
        # Total crimes
        context["total_crimes"] = await db.crimes.count_documents({})

        # Last 24 hours
        last_24h = now - timedelta(hours=24)
        context["crimes_last_24h"] = await db.crimes.count_documents(
            {"timestamp": {"$gte": last_24h}}
        )

        # Last 7 days
        last_7d = now - timedelta(days=7)
        context["crimes_last_7d"] = await db.crimes.count_documents(
            {"timestamp": {"$gte": last_7d}}
        )

        # Category distribution (last 30 days)
        last_30d = now - timedelta(days=30)
        pipeline = [
            {"$match": {"timestamp": {"$gte": last_30d}}},
            {"$group": {"_id": "$category", "count": {"$sum": 1}}},
            {"$sort": {"count": -1}},
        ]
        category_dist = await db.crimes.aggregate(pipeline).to_list(length=20)
        context["category_distribution"] = {
            doc["_id"]: doc["count"] for doc in category_dist
        }

        # Sector-wise breakdown
        sector_pipeline = [
            {"$match": {"timestamp": {"$gte": last_30d}}},
            {"$group": {
                "_id": "$sector",
                "count": {"$sum": 1},
                "avg_severity": {"$avg": "$severity"},
            }},
            {"$sort": {"count": -1}},
        ]
        sector_stats = await db.crimes.aggregate(sector_pipeline).to_list(length=20)
        context["sector_stats"] = {
            doc["_id"]: {
                "count": doc["count"],
                "avg_severity": round(doc["avg_severity"], 2),
            }
            for doc in sector_stats
        }

        # Active predictions
        active_preds = await db.predictions.count_documents(
            {"valid_until": {"$gte": now}}
        )
        context["active_predictions"] = active_preds

        # High risk predictions
        high_risk = await db.predictions.find(
            {"valid_until": {"$gte": now}, "risk_score": {"$gte": 0.7}}
        ).to_list(length=10)
        context["high_risk_zones"] = [
            {
                "grid_id": p["grid_id"],
                "risk_score": p["risk_score"],
                "category": p.get("predicted_category", "unknown"),
                "coordinates": p.get("center", {}).get("coordinates", []),
            }
            for p in high_risk
        ]

        # Hourly distribution today
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        hourly_pipeline = [
            {"$match": {"timestamp": {"$gte": today_start}}},
            {"$group": {"_id": "$hour_of_day", "count": {"$sum": 1}}},
            {"$sort": {"_id": 1}},
        ]
        hourly = await db.crimes.aggregate(hourly_pipeline).to_list(length=24)
        context["hourly_today"] = {doc["_id"]: doc["count"] for doc in hourly}

        # Check for sector-specific query
        query_lower = query.lower()
        for sector_doc in sector_stats:
            sector_name = sector_doc["_id"]
            if sector_name and sector_name.lower() in query_lower:
                # Get detailed sector data
                sector_crimes = await db.crimes.find(
                    {"sector": sector_name, "timestamp": {"$gte": last_30d}}
                ).to_list(length=100)
                context["queried_sector"] = {
                    "name": sector_name,
                    "total_crimes_30d": len(sector_crimes),
                    "categories": {},
                }
                for c in sector_crimes:
                    cat = c.get("category", "other")
                    context["queried_sector"]["categories"][cat] = (
                        context["queried_sector"]["categories"].get(cat, 0) + 1
                    )

    except Exception as e:
        context["error"] = f"Failed to fetch some context: {str(e)}"

    return context


async def get_chat_response(
    message: str,
    conversation_history: list = None,
) -> dict:
    """Generate a chatbot response with crime context enrichment."""

    # Fetch crime context
    context = await _get_crime_context(message)

    context_text = f"""
=== CURRENT CRIME DATABASE CONTEXT ===
Total crimes in database: {context.get('total_crimes', 'N/A')}
Crimes in last 24 hours: {context.get('crimes_last_24h', 'N/A')}
Crimes in last 7 days: {context.get('crimes_last_7d', 'N/A')}
Active predictions: {context.get('active_predictions', 'N/A')}

Category Distribution (last 30 days): {context.get('category_distribution', {})}

Sector Statistics: {context.get('sector_stats', {})}

High Risk Zones: {context.get('high_risk_zones', [])}

Hourly Distribution Today: {context.get('hourly_today', {})}
"""

    if "queried_sector" in context:
        qs = context["queried_sector"]
        context_text += f"\nDetailed data for {qs['name']}: {qs['total_crimes_30d']} crimes in 30 days. Categories: {qs['categories']}"

    # Build messages
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    if conversation_history:
        for msg in conversation_history[-6:]:  # Keep last 6 messages
            messages.append({"role": msg.get("role", "user"), "content": msg.get("content", "")})

    messages.append({
        "role": "user",
        "content": f"{context_text}\n\n--- USER QUESTION ---\n{message}",
    })

    # Generate response
    if openai_client and settings.OPENAI_API_KEY:
        try:
            response = await openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=messages,
                max_tokens=800,
                temperature=0.7,
            )
            reply = response.choices[0].message.content
        except Exception as e:
            reply = _generate_fallback_response(message, context)
    else:
        # Fallback: generate response without LLM
        reply = _generate_fallback_response(message, context)

    # Generate suggestions
    suggestions = _generate_suggestions(message, context)

    # Log to database
    try:
        db = get_database()
        if db is not None:
            await db.chat_logs.insert_one({
                "query": message,
                "response": reply,
                "context_summary": {
                    "total_crimes": context.get("total_crimes"),
                    "crimes_24h": context.get("crimes_last_24h"),
                },
                "timestamp": datetime.utcnow(),
            })
    except Exception:
        pass

    return {
        "reply": reply,
        "context_used": {
            "total_crimes": context.get("total_crimes", 0),
            "crimes_24h": context.get("crimes_last_24h", 0),
            "active_predictions": context.get("active_predictions", 0),
        },
        "suggestions": suggestions,
    }


def _generate_fallback_response(message: str, context: dict) -> str:
    """Generate an intelligent response without LLM API (offline mode)."""
    msg = message.lower()
    total = context.get("total_crimes", 0)
    crimes_24h = context.get("crimes_last_24h", 0)
    crimes_7d = context.get("crimes_last_7d", 0)
    categories = context.get("category_distribution", {})
    sectors = context.get("sector_stats", {})
    high_risk = context.get("high_risk_zones", [])

    if any(word in msg for word in ["patrol", "deploy", "officers", "tonight"]):
        response = "## 🚔 Patrol Deployment Recommendation\n\n"
        if high_risk:
            response += "Based on current predictions, I recommend focusing patrols on these high-risk zones:\n\n"
            for i, zone in enumerate(high_risk[:5], 1):
                response += f"**{i}. {zone['grid_id']}** — Risk: {zone['risk_score']:.0%} | Type: {zone['category']}\n"
        else:
            response += "No active high-risk predictions at this time. "

        if sectors:
            top_sector = max(sectors.items(), key=lambda x: x[1]["count"])
            response += f"\n\n📍 **Highest activity sector:** {top_sector[0]} with {top_sector[1]['count']} incidents (avg severity: {top_sector[1]['avg_severity']})"
        return response

    elif any(word in msg for word in ["trend", "pattern", "increase", "decrease"]):
        response = "## 📈 Crime Trend Analysis\n\n"
        response += f"- **Total records:** {total}\n"
        response += f"- **Last 24 hours:** {crimes_24h}\n"
        response += f"- **Last 7 days:** {crimes_7d}\n\n"
        if categories:
            response += "**Top Crime Categories (30 days):**\n"
            for cat, count in list(categories.items())[:5]:
                response += f"- {cat.replace('_', ' ').title()}: {count} incidents\n"

        # Check for sector-specific query
        if "queried_sector" in context:
            qs = context["queried_sector"]
            response += f"\n**{qs['name']} Details:**\n- Total crimes (30d): {qs['total_crimes_30d']}\n"
            for cat, cnt in qs["categories"].items():
                response += f"  - {cat}: {cnt}\n"
        return response

    elif any(word in msg for word in ["sector", "area", "zone", "region"]):
        response = "## 📍 Sector Analysis\n\n"
        if sectors:
            for sector, stats in sectors.items():
                response += f"**{sector}:** {stats['count']} crimes | Avg Severity: {stats['avg_severity']}\n"
        else:
            response += "No sector data available yet.\n"
        return response

    elif any(word in msg for word in ["predict", "forecast", "hotspot", "risk"]):
        response = "## 🔮 Prediction Summary\n\n"
        response += f"Active predictions: {context.get('active_predictions', 0)}\n\n"
        if high_risk:
            response += "**Current High-Risk Zones:**\n"
            for zone in high_risk[:5]:
                response += f"- {zone['grid_id']}: {zone['risk_score']:.0%} risk ({zone['category']})\n"
        else:
            response += "No high-risk predictions active. Run a new prediction cycle for updated results."
        return response

    elif any(word in msg for word in ["summary", "overview", "status", "report"]):
        response = "## 📊 Crime Dashboard Summary\n\n"
        response += f"| Metric | Value |\n|--------|-------|\n"
        response += f"| Total Records | {total} |\n"
        response += f"| Last 24h | {crimes_24h} |\n"
        response += f"| Last 7 Days | {crimes_7d} |\n"
        response += f"| Active Predictions | {context.get('active_predictions', 0)} |\n"
        response += f"| High-Risk Zones | {len(high_risk)} |\n"
        return response

    else:
        response = f"## 🤖 CrimeWatch AI\n\n"
        response += f"I'm your crime analysis assistant. Here's a quick summary:\n\n"
        response += f"- **{total}** total crime records\n"
        response += f"- **{crimes_24h}** crimes in the last 24 hours\n"
        response += f"- **{len(high_risk)}** high-risk zones active\n\n"
        response += "Try asking me about:\n"
        response += "- 🚔 \"Where should I deploy patrols tonight?\"\n"
        response += "- 📈 \"What is the trend for theft in Sector 4?\"\n"
        response += "- 📍 \"Show me the sector breakdown\"\n"
        response += "- 🔮 \"What are the current hotspot predictions?\"\n"
        return response


def _generate_suggestions(message: str, context: dict) -> list:
    """Generate follow-up question suggestions."""
    suggestions = []
    msg = message.lower()

    if "patrol" in msg:
        suggestions = [
            "What are the peak crime hours tonight?",
            "Show sector-by-sector breakdown",
            "Which crime types are most common this week?",
        ]
    elif "trend" in msg:
        suggestions = [
            "Compare this week to last week",
            "Which sectors saw the biggest increase?",
            "Where should I deploy patrols tonight?",
        ]
    elif "sector" in msg:
        suggestions = [
            "What is the risk forecast for this sector?",
            "Show crime trends for this area",
            "Recommend patrol deployment",
        ]
    else:
        suggestions = [
            "Where should I deploy patrols tonight?",
            "What are the current crime trends?",
            "Show me a sector breakdown",
            "What are the hotspot predictions?",
        ]

    return suggestions[:4]

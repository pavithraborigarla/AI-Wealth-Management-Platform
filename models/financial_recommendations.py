
from database.db import get_db_connection


def generate_financial_recommendations(
    user_id,
    language="en"
):
    connection = get_db_connection()

    try:
        result = connection.execute("""
            SELECT
                SUM(CASE WHEN transaction_type = 'Income'
                    THEN amount ELSE 0 END) AS income,

                SUM(CASE WHEN transaction_type = 'Expense'
                    THEN amount ELSE 0 END) AS expenses

            FROM transactions
            WHERE user_id = ?
              AND strftime('%Y-%m', transaction_date)
                  = strftime('%Y-%m', 'now', 'localtime')
        """, (user_id,)).fetchone()

        income = float(result["income"] or 0)
        expenses = float(result["expenses"] or 0)

        recommendations = []

        messages = {
            "en": {
                "no_income": "Add your income details to receive personalized financial recommendations.",
                "high_expenses": "Your expenses are higher than your income. Review unnecessary spending.",
                "high_spending": "You are spending more than 80% of your income. Try reducing non-essential expenses.",
                "normal_spending": "Your expenses are within 80% of your income. Continue maintaining this habit.",
                "low_savings": "Try saving at least 20% of your monthly income, if affordable.",
                "good_savings": "Good job! You are maintaining a savings rate of at least 20%.",
                "emergency": "Consider building an emergency fund of ₹{amount:.2f}, equivalent to six months of your current monthly expenses."
            },

            "te": {
                "no_income": "వ్యక్తిగత ఆర్థిక సలహాలను పొందడానికి మీ ఆదాయ వివరాలను నమోదు చేయండి.",
                "high_expenses": "మీ ఖర్చులు మీ ఆదాయం కంటే ఎక్కువగా ఉన్నాయి. అవసరం లేని ఖర్చులను పరిశీలించండి.",
                "high_spending": "మీ ఆదాయంలో 80% కంటే ఎక్కువ ఖర్చు చేస్తున్నారు. అవసరం లేని ఖర్చులను తగ్గించండి.",
                "normal_spending": "మీ ఖర్చులు మీ ఆదాయంలో 80% లోపే ఉన్నాయి. ఇదే అలవాటును కొనసాగించండి.",
                "low_savings": "సాధ్యమైతే మీ నెలవారీ ఆదాయంలో కనీసం 20% పొదుపు చేయడానికి ప్రయత్నించండి.",
                "good_savings": "చాలా బాగుంది! మీరు కనీసం 20% పొదుపు చేస్తున్నారు.",
                "emergency": "ఆరు నెలల ప్రస్తుత ఖర్చులకు సమానంగా ₹{amount:.2f} అత్యవసర నిధిని ఏర్పాటు చేసుకోవడానికి ప్రయత్నించండి."
            },

            "hi": {
                "no_income": "व्यक्तिगत वित्तीय सुझाव पाने के लिए अपनी आय का विवरण जोड़ें।",
                "high_expenses": "आपके खर्च आपकी आय से अधिक हैं। अनावश्यक खर्चों की समीक्षा करें।",
                "high_spending": "आप अपनी आय का 80% से अधिक खर्च कर रहे हैं। गैर-जरूरी खर्च कम करने का प्रयास करें।",
                "normal_spending": "आपके खर्च आपकी आय के 80% के भीतर हैं। इस आदत को बनाए रखें।",
                "low_savings": "यदि संभव हो, तो अपनी मासिक आय का कम से कम 20% बचाने का प्रयास करें।",
                "good_savings": "बहुत अच्छा! आप कम से कम 20% बचत कर रहे हैं।",
                "emergency": "अपने वर्तमान छह महीने के खर्चों के बराबर ₹{amount:.2f} का आपातकालीन फंड बनाने पर विचार करें।"
            },

            "ta": {
                "no_income": "தனிப்பயனாக்கப்பட்ட நிதி பரிந்துரைகளைப் பெற உங்கள் வருமான விவரங்களைச் சேர்க்கவும்.",
                "high_expenses": "உங்கள் செலவுகள் வருமானத்தை விட அதிகமாக உள்ளன. தேவையற்ற செலவுகளை ஆய்வு செய்யுங்கள்.",
                "high_spending": "உங்கள் வருமானத்தில் 80% க்கும் அதிகமாக செலவிடுகிறீர்கள். தேவையற்ற செலவுகளைக் குறைக்க முயற்சிக்கவும்.",
                "normal_spending": "உங்கள் செலவுகள் வருமானத்தில் 80% க்குள் உள்ளன. இந்த பழக்கத்தைத் தொடருங்கள்.",
                "low_savings": "முடிந்தால் உங்கள் மாத வருமானத்தில் குறைந்தது 20% சேமிக்க முயற்சிக்கவும்.",
                "good_savings": "நன்று! நீங்கள் குறைந்தது 20% சேமித்து வருகிறீர்கள்.",
                "emergency": "உங்கள் தற்போதைய ஆறு மாத செலவுகளுக்கு சமமாக ₹{amount:.2f} அவசரகால நிதியை உருவாக்குங்கள்."
            }
        }

        text = messages.get(language, messages["en"])

        if income == 0:
            recommendations.append(text["no_income"])

        elif expenses > income:
            recommendations.append(text["high_expenses"])

        elif expenses > income * 0.8:
            recommendations.append(text["high_spending"])

        else:
            recommendations.append(text["normal_spending"])

        savings = income - expenses

        if income > 0 and savings < income * 0.2:
            recommendations.append(text["low_savings"])

        elif income > 0:
            recommendations.append(text["good_savings"])

        if income > 0:
            emergency_target = expenses * 6

            recommendations.append(
                text["emergency"].format(amount=emergency_target)
            )

        return recommendations

    finally:
        connection.close()

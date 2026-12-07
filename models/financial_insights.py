
def generate_financial_insights(
    total_income,
    total_expenses,
    total_savings,
    language="en"
):

    insights = []

    # Supported language messages
    messages = {

        "en": {
            "no_income": "You have not recorded any income yet. Start by adding your income.",
            "income": "Your total recorded income is ₹{:.2f}.",
            "warning": "Warning: Your expenses are higher than your income. Try reducing unnecessary spending.",
            "high_expense": "You are spending more than 80% of your income. Try to control your expenses.",
            "normal_expense": "Your expenses are within 80% of your income. Keep monitoring your spending.",
            "positive_savings": "Great! You have a positive balance of ₹{:.2f}.",
            "negative_savings": "Your current financial balance is negative. Focus on reducing expenses.",
            "zero_savings": "Your income and expenses are currently equal."
        },

        "te": {
            "no_income": "మీరు ఇంకా ఆదాయాన్ని నమోదు చేయలేదు. ముందుగా మీ ఆదాయాన్ని జోడించండి.",
            "income": "మీరు నమోదు చేసిన మొత్తం ఆదాయం ₹{:.2f}.",
            "warning": "హెచ్చరిక: మీ ఖర్చులు మీ ఆదాయం కంటే ఎక్కువగా ఉన్నాయి. అవసరం లేని ఖర్చులను తగ్గించండి.",
            "high_expense": "మీ ఆదాయంలో 80% కంటే ఎక్కువ ఖర్చు చేస్తున్నారు. మీ ఖర్చులను నియంత్రించడానికి ప్రయత్నించండి.",
            "normal_expense": "మీ ఖర్చులు మీ ఆదాయంలో 80% లోపే ఉన్నాయి. మీ ఖర్చులను గమనిస్తూ ఉండండి.",
            "positive_savings": "చాలా బాగుంది! మీ వద్ద ₹{:.2f} సానుకూల పొదుపు ఉంది.",
            "negative_savings": "మీ ప్రస్తుత ఆర్థిక నిల్వ ప్రతికూలంగా ఉంది. ఖర్చులను తగ్గించడంపై దృష్టి పెట్టండి.",
            "zero_savings": "ప్రస్తుతం మీ ఆదాయం మరియు ఖర్చులు సమానంగా ఉన్నాయి."
        },

        "hi": {
            "no_income": "आपने अभी तक कोई आय दर्ज नहीं की है। पहले अपनी आय जोड़ें।",
            "income": "आपकी दर्ज की गई कुल आय ₹{:.2f} है।",
            "warning": "चेतावनी: आपके खर्च आपकी आय से अधिक हैं। अनावश्यक खर्च कम करने का प्रयास करें।",
            "high_expense": "आप अपनी आय का 80% से अधिक खर्च कर रहे हैं। अपने खर्चों को नियंत्रित करने का प्रयास करें।",
            "normal_expense": "आपके खर्च आपकी आय के 80% के भीतर हैं। अपने खर्चों पर नज़र रखें।",
            "positive_savings": "बहुत अच्छा! आपके पास ₹{:.2f} का सकारात्मक बचत शेष है।",
            "negative_savings": "आपकी वर्तमान वित्तीय शेष राशि नकारात्मक है। खर्च कम करने पर ध्यान दें।",
            "zero_savings": "वर्तमान में आपकी आय और खर्च बराबर हैं।"
        },

        "ta": {
            "no_income": "நீங்கள் இன்னும் வருமானத்தைப் பதிவு செய்யவில்லை. முதலில் உங்கள் வருமானத்தைச் சேர்க்கவும்.",
            "income": "நீங்கள் பதிவு செய்த மொத்த வருமானம் ₹{:.2f}.",
            "warning": "எச்சரிக்கை: உங்கள் செலவுகள் வருமானத்தை விட அதிகமாக உள்ளன. தேவையற்ற செலவுகளைக் குறைக்கவும்.",
            "high_expense": "உங்கள் வருமானத்தில் 80% க்கும் அதிகமாகச் செலவிடுகிறீர்கள். செலவுகளைக் கட்டுப்படுத்த முயற்சிக்கவும்.",
            "normal_expense": "உங்கள் செலவுகள் வருமானத்தில் 80% க்குள் உள்ளன. உங்கள் செலவுகளைக் கண்காணிக்கவும்.",
            "positive_savings": "அருமை! உங்களிடம் ₹{:.2f} நேர்மறையான சேமிப்பு உள்ளது.",
            "negative_savings": "உங்கள் தற்போதைய நிதி இருப்பு எதிர்மறையாக உள்ளது. செலவுகளைக் குறைப்பதில் கவனம் செலுத்துங்கள்.",
            "zero_savings": "தற்போது உங்கள் வருமானமும் செலவுகளும் சமமாக உள்ளன."
        }
    }

    # Select language; default to English
    text = messages.get(language, messages["en"])

    # 1. Analyze income
    if total_income <= 0:
        insights.append(text["no_income"])
    else:
        insights.append(
            text["income"].format(total_income)
        )

    # 2. Analyze expenses
    if total_expenses > total_income and total_income > 0:
        insights.append(text["warning"])

    elif total_income > 0:
        expense_percentage = (total_expenses / total_income) * 100

        if expense_percentage > 80:
            insights.append(text["high_expense"])
        else:
            insights.append(text["normal_expense"])

    # 3. Analyze savings
    if total_savings > 0:
        insights.append(
            text["positive_savings"].format(total_savings)
        )

    elif total_savings < 0:
        insights.append(text["negative_savings"])

    else:
        insights.append(text["zero_savings"])

    return insights

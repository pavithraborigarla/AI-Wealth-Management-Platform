
def get_government_schemes(language="en"):

    schemes = {
        "en": [
            {
                "name": "Pradhan Mantri Jan Dhan Yojana",
                "category": "Banking and Financial Inclusion",
                "description": "Provides access to basic banking services and eligible financial benefits.",
                "eligibility": "Individuals eligible to open a basic savings bank account under scheme rules.",
                "official_link": "https://pmjdy.gov.in/"
            },
            {
                "name": "Pradhan Mantri Mudra Yojana",
                "category": "Business Loans",
                "description": "Provides institutional credit support to eligible micro and small businesses.",
                "eligibility": "Eligible non-corporate, non-farm micro and small business activities.",
                "official_link": "https://www.mudra.org.in/"
            },
            {
                "name": "Sukanya Samriddhi Yojana",
                "category": "Girl Child Savings",
                "description": "A government-backed savings scheme for the future of an eligible girl child.",
                "eligibility": "Account can generally be opened by a guardian for a girl child below 10 years.",
                "official_link": "https://www.indiapost.gov.in/"
            },
            {
                "name": "Atal Pension Yojana",
                "category": "Pension",
                "description": "A contributory pension scheme for eligible subscribers.",
                "eligibility": "Indian citizens aged 18 to 40 who meet the scheme's eligibility conditions.",
                "official_link": "https://www.npscra.nsdl.co.in/"
            }
        ],

        "te": [
            {
                "name": "Pradhan Mantri Jan Dhan Yojana",
                "category": "బ్యాంకింగ్ మరియు ఆర్థిక సమ్మిళితం",
                "description": "ప్రాథమిక బ్యాంకింగ్ సేవలు మరియు అర్హత కలిగిన ఆర్థిక ప్రయోజనాలను అందిస్తుంది.",
                "eligibility": "పథకం నిబంధనల ప్రకారం ప్రాథమిక పొదుపు బ్యాంకు ఖాతా తెరవడానికి అర్హులైన వ్యక్తులు.",
                "official_link": "https://pmjdy.gov.in/"
            },
            {
                "name": "Pradhan Mantri Mudra Yojana",
                "category": "వ్యాపార రుణాలు",
                "description": "అర్హత కలిగిన సూక్ష్మ మరియు చిన్న వ్యాపారాలకు సంస్థాగత రుణ సహాయాన్ని అందిస్తుంది.",
                "eligibility": "అర్హత కలిగిన కార్పొరేట్ కాని, వ్యవసాయేతర సూక్ష్మ మరియు చిన్న వ్యాపార కార్యకలాపాలు.",
                "official_link": "https://www.mudra.org.in/"
            },
            {
                "name": "Sukanya Samriddhi Yojana",
                "category": "బాలికల పొదుపు పథకం",
                "description": "అర్హత కలిగిన బాలిక భవిష్యత్తు కోసం ప్రభుత్వం మద్దతుతో నిర్వహించే పొదుపు పథకం.",
                "eligibility": "సాధారణంగా 10 సంవత్సరాల కంటే తక్కువ వయస్సు ఉన్న బాలిక కోసం సంరక్షకుడు ఖాతా తెరవవచ్చు.",
                "official_link": "https://www.indiapost.gov.in/"
            },
            {
                "name": "Atal Pension Yojana",
                "category": "పెన్షన్",
                "description": "అర్హత కలిగిన సభ్యుల కోసం విరాళాల ఆధారిత పెన్షన్ పథకం.",
                "eligibility": "పథకం నిబంధనలను పాటించే 18 నుండి 40 సంవత్సరాల వయస్సు గల భారతీయ పౌరులు.",
                "official_link": "https://www.npscra.nsdl.co.in/"
            }
        ],

        "hi": [
            {
                "name": "Pradhan Mantri Jan Dhan Yojana",
                "category": "बैंकिंग और वित्तीय समावेशन",
                "description": "बुनियादी बैंकिंग सेवाओं और पात्र वित्तीय लाभों तक पहुंच प्रदान करती है।",
                "eligibility": "योजना के नियमों के अनुसार बुनियादी बचत बैंक खाता खोलने के पात्र व्यक्ति।",
                "official_link": "https://pmjdy.gov.in/"
            },
            {
                "name": "Pradhan Mantri Mudra Yojana",
                "category": "व्यवसाय ऋण",
                "description": "पात्र सूक्ष्म और छोटे व्यवसायों को संस्थागत ऋण सहायता प्रदान करती है।",
                "eligibility": "पात्र गैर-कॉर्पोरेट और गैर-कृषि सूक्ष्म एवं लघु व्यवसाय गतिविधियां।",
                "official_link": "https://www.mudra.org.in/"
            },
            {
                "name": "Sukanya Samriddhi Yojana",
                "category": "बालिका बचत योजना",
                "description": "पात्र बालिका के भविष्य के लिए सरकार समर्थित बचत योजना।",
                "eligibility": "आमतौर पर 10 वर्ष से कम आयु की बालिका के लिए अभिभावक खाता खोल सकता है।",
                "official_link": "https://www.indiapost.gov.in/"
            },
            {
                "name": "Atal Pension Yojana",
                "category": "पेंशन",
                "description": "पात्र सदस्यों के लिए अंशदान आधारित पेंशन योजना।",
                "eligibility": "योजना की शर्तों को पूरा करने वाले 18 से 40 वर्ष की आयु के भारतीय नागरिक।",
                "official_link": "https://www.npscra.nsdl.co.in/"
            }
        ],

        "ta": [
            {
                "name": "Pradhan Mantri Jan Dhan Yojana",
                "category": "வங்கி மற்றும் நிதி உள்ளடக்கம்",
                "description": "அடிப்படை வங்கிச் சேவைகள் மற்றும் தகுதியான நிதிப் பலன்களை வழங்குகிறது.",
                "eligibility": "திட்ட விதிகளின்படி அடிப்படை சேமிப்பு வங்கிக் கணக்கைத் தொடங்கத் தகுதியான நபர்கள்.",
                "official_link": "https://pmjdy.gov.in/"
            },
            {
                "name": "Pradhan Mantri Mudra Yojana",
                "category": "தொழில் கடன்கள்",
                "description": "தகுதியான குறு மற்றும் சிறு தொழில்களுக்கு நிறுவனக் கடன் உதவியை வழங்குகிறது.",
                "eligibility": "தகுதியான நிறுவனமல்லாத, விவசாயமல்லாத குறு மற்றும் சிறு தொழில் நடவடிக்கைகள்.",
                "official_link": "https://www.mudra.org.in/"
            },
            {
                "name": "Sukanya Samriddhi Yojana",
                "category": "பெண் குழந்தை சேமிப்புத் திட்டம்",
                "description": "தகுதியான பெண் குழந்தையின் எதிர்காலத்திற்கான அரசால் ஆதரிக்கப்படும் சேமிப்புத் திட்டம்.",
                "eligibility": "பொதுவாக 10 வயதிற்குக் குறைவான பெண் குழந்தைக்காக பாதுகாவலர் கணக்கைத் தொடங்கலாம்.",
                "official_link": "https://www.indiapost.gov.in/"
            },
            {
                "name": "Atal Pension Yojana",
                "category": "ஓய்வூதியம்",
                "description": "தகுதியான சந்தாதாரர்களுக்கான பங்களிப்பு அடிப்படையிலான ஓய்வூதியத் திட்டம்.",
                "eligibility": "திட்ட நிபந்தனைகளைப் பூர்த்தி செய்யும் 18 முதல் 40 வயதுடைய இந்தியக் குடிமக்கள்.",
                "official_link": "https://www.npscra.nsdl.co.in/"
            }
        ]
    }

    return schemes.get(language, schemes["en"])

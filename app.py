from flask import Flask, jsonify, redirect, render_template_string, request, session, url_for

app = Flask(__name__)
app.secret_key = "medicine-scanner-demo-secret-key"

# Dummy medicine knowledge base
MEDICINE_DATA = {
    "dolo 650": {
        "medicine_name": "Dolo 650",
        "purpose": "Used to reduce fever and body pain.",
        "type": "Tablet",
        "simple_explanation": "This medicine helps lower fever and gives relief from body pain.",
        "side_effects": ["Nausea", "Mild stomach upset", "Skin rash (rare)"],
        "serious_warnings": ["Liver damage if taken too much"],
        "avoid_for": ["Severe liver disease", "Allergy to paracetamol"],
        "food_alcohol": "Can be taken after food. Avoid alcohol.",
        "dosage_guidance": "Usually 1 tablet every 6-8 hours if needed.",
        "frequency": "1 to 3 times a day (based on need)",
        "generic_alternatives": [
            {"name": "Paracetamol 650", "note": "Common and usually cheaper"},
            {"name": "Calpol 650", "note": "Commonly available"},
        ],
        "price_range_inr": "INR 25-45 per strip (10 tablets)",
    },
    "paracetamol": {
        "medicine_name": "Paracetamol",
        "purpose": "Used for fever and pain relief.",
        "type": "Tablet/Syrup",
        "simple_explanation": "This medicine is used to reduce fever and mild pain.",
        "side_effects": ["Nausea", "Rash (rare)"],
        "serious_warnings": ["Liver risk in overdose"],
        "avoid_for": ["Severe liver disease"],
        "food_alcohol": "Can be taken with or after food. Avoid alcohol.",
        "dosage_guidance": "Follow label dose by age and strength.",
        "frequency": "Every 6-8 hours if needed",
        "generic_alternatives": [
            {"name": "Dolo 650", "note": "Popular brand in India"},
            {"name": "Crocin", "note": "Commonly available"},
        ],
        "price_range_inr": "INR 15-40 depending on brand",
    },
    "cetirizine": {
        "medicine_name": "Cetirizine",
        "purpose": "Used to relieve allergy symptoms.",
        "type": "Tablet/Syrup",
        "simple_explanation": "This medicine helps with sneezing, runny nose, and itching due to allergy.",
        "side_effects": ["Sleepiness", "Dry mouth", "Headache"],
        "serious_warnings": ["Can cause drowsiness in some people"],
        "avoid_for": ["Severe kidney disease (doctor advice needed)"],
        "food_alcohol": "Can be taken with or without food. Avoid alcohol.",
        "dosage_guidance": "Usually once daily, often at night.",
        "frequency": "Once a day",
        "generic_alternatives": [
            {"name": "Levocetirizine", "note": "Similar anti-allergy option"},
            {"name": "Fexofenadine", "note": "Less sleepiness for some people"},
        ],
        "price_range_inr": "INR 20-80 based on brand",
    },
}

TRANSLATIONS = {
    "hindi": {
        "Always follow doctor’s advice.": "हमेशा डॉक्टर की सलाह का पालन करें।",
        "Likely Genuine": "संभवतः असली",
        "Possibly Fake": "संभवतः नकली",
        "Safe": "सुरक्षित",
        "Use with caution": "सावधानी से उपयोग करें",
        "Risky": "जोखिम भरा",
    },
    "telugu": {
        "Always follow doctor’s advice.": "ఎల్లప్పుడూ డాక్టర్ సలహాను పాటించండి.",
        "Likely Genuine": "అసలైనదిగా అనిపిస్తోంది",
        "Possibly Fake": "నకిలీ అయ్యి ఉండవచ్చు",
        "Safe": "సురక్షితం",
        "Use with caution": "జాగ్రత్తగా వాడాలి",
        "Risky": "ప్రమాదకరం",
    },
}

UI_TEXT = {
    "english": {
        "login_title": "Login - Medicine Scanner AI",
        "login_continue": "Login to continue",
        "username": "Username",
        "password": "Password",
        "login_btn": "Login",
        "lang": "Language",
        "login_error": "Please enter both username and password.",
        "app_title": "Medicine Scanner AI",
        "app_subtitle": "Simple medicine helper with safety-first guidance",
        "logout": "Logout",
        "medicine_name": "Medicine name:",
        "medicine_name_ph": "e.g. Dolo 650",
        "tip_name_or_image": "Tip: Enter a name OR upload an image.",
        "upload_image": "Upload medicine image (optional):",
        "no_file": "No file selected",
        "age": "Age:",
        "age_ph": "e.g. 30",
        "conditions": "Health conditions (comma separated):",
        "conditions_ph": "e.g. liver disease, pregnant",
        "question": "Question (optional):",
        "question_ph": "e.g. Can I take this for headache?",
        "scan_btn": "Scan Medicine",
        "scan_result": "Scan Result",
        "scan_complete": "Medicine Scan Complete",
        "purpose": "Purpose",
        "type": "Type",
        "simple_explanation": "Simple Explanation",
        "safety_alerts": "Safety Alerts",
        "common_side_effects": "Common Side Effects",
        "serious_warnings": "Serious Warnings",
        "who_should_not_take": "Who Should Not Take",
        "personalized_suggestion": "Personalized Suggestion",
        "result": "Result",
        "dosage_reminder": "Dosage and Reminder",
        "when_to_take": "When to take",
        "frequency": "Frequency",
        "guidance": "Guidance",
        "disclaimer": "Disclaimer",
        "suggested_timings": "Suggested Timings",
        "alternatives_price": "Alternatives and Price",
        "estimated_price": "Estimated Price",
        "fake_check": "Fake Medicine Check",
        "chat_box": "Chat with Medicine Assistant",
        "chat_ph": "Ask: Can I take this for headache?",
        "chat_send": "Send",
        "chat_mic": "Mic",
        "chat_speak": "Speak",
        "thinking": "Thinking...",
        "no_answer": "No answer available.",
        "voice_not_supported": "Voice input is not supported in this browser.",
        "scan_another": "Scan Another Medicine",
    },
    "hindi": {
        "login_title": "लॉगिन - मेडिसिन स्कैनर AI",
        "login_continue": "जारी रखने के लिए लॉगिन करें",
        "username": "यूज़रनेम",
        "password": "पासवर्ड",
        "login_btn": "लॉगिन",
        "lang": "भाषा",
        "login_error": "कृपया यूज़रनेम और पासवर्ड दोनों दर्ज करें।",
        "app_title": "मेडिसिन स्कैनर AI",
        "app_subtitle": "सुरक्षित और आसान मेडिसिन जानकारी",
        "logout": "लॉगआउट",
        "medicine_name": "दवा का नाम:",
        "medicine_name_ph": "जैसे Dolo 650",
        "tip_name_or_image": "सुझाव: नाम लिखें या इमेज अपलोड करें।",
        "upload_image": "दवा की इमेज अपलोड करें (वैकल्पिक):",
        "no_file": "कोई फ़ाइल नहीं चुनी गई",
        "age": "उम्र:",
        "age_ph": "जैसे 30",
        "conditions": "स्वास्थ्य स्थितियां (कॉमा से अलग):",
        "conditions_ph": "जैसे liver disease, pregnant",
        "question": "प्रश्न (वैकल्पिक):",
        "question_ph": "जैसे क्या मैं इसे सिरदर्द में ले सकता/सकती हूँ?",
        "scan_btn": "दवा स्कैन करें",
        "scan_result": "स्कैन परिणाम",
        "scan_complete": "दवा स्कैन पूरा हुआ",
        "purpose": "उपयोग",
        "type": "प्रकार",
        "simple_explanation": "सरल जानकारी",
        "safety_alerts": "सुरक्षा चेतावनी",
        "common_side_effects": "सामान्य साइड इफेक्ट",
        "serious_warnings": "गंभीर चेतावनी",
        "who_should_not_take": "कौन न ले",
        "personalized_suggestion": "व्यक्तिगत सुझाव",
        "result": "परिणाम",
        "dosage_reminder": "खुराक और रिमाइंडर",
        "when_to_take": "कब लें",
        "frequency": "कितनी बार",
        "guidance": "मार्गदर्शन",
        "disclaimer": "अस्वीकरण",
        "suggested_timings": "सुझाए गए समय",
        "alternatives_price": "विकल्प और कीमत",
        "estimated_price": "अनुमानित कीमत",
        "fake_check": "नकली दवा जांच",
        "chat_box": "दवा सहायक से चैट",
        "chat_ph": "पूछें: क्या मैं इसे सिरदर्द में ले सकता/सकती हूँ?",
        "chat_send": "भेजें",
        "chat_mic": "माइक",
        "chat_speak": "बोलें",
        "thinking": "सोच रहा हूँ...",
        "no_answer": "उत्तर उपलब्ध नहीं है।",
        "voice_not_supported": "इस ब्राउज़र में वॉइस इनपुट सपोर्ट नहीं है।",
        "scan_another": "एक और दवा स्कैन करें",
    },
    "telugu": {
        "login_title": "లాగిన్ - మెడిసిన్ స్కానర్ AI",
        "login_continue": "కొనసాగడానికి లాగిన్ చేయండి",
        "username": "యూజర్ నేమ్",
        "password": "పాస్‌వర్డ్",
        "login_btn": "లాగిన్",
        "lang": "భాష",
        "login_error": "దయచేసి యూజర్ నేమ్ మరియు పాస్‌వర్డ్ రెండూ ఇవ్వండి.",
        "app_title": "మెడిసిన్ స్కానర్ AI",
        "app_subtitle": "సురక్షితమైన మరియు సులభమైన మెడిసిన్ సమాచారం",
        "logout": "లాగ్ఔట్",
        "medicine_name": "మెడిసిన్ పేరు:",
        "medicine_name_ph": "ఉదా: Dolo 650",
        "tip_name_or_image": "సూచన: పేరు టైప్ చేయండి లేదా చిత్రం అప్‌లోడ్ చేయండి.",
        "upload_image": "మెడిసిన్ చిత్రం అప్‌లోడ్ చేయండి (ఐచ్చికం):",
        "no_file": "ఫైల్ ఎంచుకోలేదు",
        "age": "వయస్సు:",
        "age_ph": "ఉదా: 30",
        "conditions": "ఆరోగ్య పరిస్థితులు (కామాతో వేరు చేయండి):",
        "conditions_ph": "ఉదా: liver disease, pregnant",
        "question": "ప్రశ్న (ఐచ్చికం):",
        "question_ph": "ఉదా: దీన్ని తలనొప్పికి తీసుకోవచ్చా?",
        "scan_btn": "మెడిసిన్ స్కాన్ చేయండి",
        "scan_result": "స్కాన్ ఫలితం",
        "scan_complete": "మెడిసిన్ స్కాన్ పూర్తైంది",
        "purpose": "ఉపయోగం",
        "type": "రకం",
        "simple_explanation": "సులభ వివరణ",
        "safety_alerts": "భద్రత హెచ్చరికలు",
        "common_side_effects": "సాధారణ దుష్ప్రభావాలు",
        "serious_warnings": "తీవ్ర హెచ్చరికలు",
        "who_should_not_take": "ఎవరు తీసుకోకూడదు",
        "personalized_suggestion": "వ్యక్తిగత సూచన",
        "result": "ఫలితం",
        "dosage_reminder": "డోసేజ్ మరియు రిమైండర్",
        "when_to_take": "ఎప్పుడు తీసుకోవాలి",
        "frequency": "ఎన్ని సార్లు",
        "guidance": "మార్గదర్శకం",
        "disclaimer": "డిస్క్లైమర్",
        "suggested_timings": "సూచించిన సమయాలు",
        "alternatives_price": "ప్రత్యామ్నాయాలు మరియు ధర",
        "estimated_price": "అంచనా ధర",
        "fake_check": "నకిలీ మందు తనిఖీ",
        "chat_box": "మెడిసిన్ అసిస్టెంట్‌తో చాట్",
        "chat_ph": "అడగండి: దీన్ని తలనొప్పికి తీసుకోవచ్చా?",
        "chat_send": "పంపండి",
        "chat_mic": "మైక్",
        "chat_speak": "వాయిస్",
        "thinking": "ఆలోచిస్తున్నాను...",
        "no_answer": "సమాధానం అందుబాటులో లేదు.",
        "voice_not_supported": "ఈ బ్రౌజర్‌లో వాయిస్ ఇన్‌పుట్ సపోర్ట్ లేదు.",
        "scan_another": "మరొక మెడిసిన్ స్కాన్ చేయండి",
    },
}


def translate_text(text, language):
    if language in ("english", "en"):
        return text
    language_map = TRANSLATIONS.get(language, {})
    return language_map.get(text, text)


def normalize_medicine_name(name):
    return (name or "").strip().lower()


def get_ui_language():
    lang = normalize_medicine_name(session.get("ui_lang") or "english")
    return lang if lang in UI_TEXT else "english"


def t(key, lang):
    return UI_TEXT.get(lang, UI_TEXT["english"]).get(key, key)


@app.before_request
def require_login_for_pages():
    allowed = {"login", "chat"}
    if request.endpoint in allowed:
        return None
    if request.endpoint == "static":
        return None
    if not session.get("logged_in"):
        return redirect(url_for("login"))
    return None


def check_personalized_safety(medicine, profile):
    age = profile.get("age")
    conditions = [c.lower() for c in profile.get("health_conditions", [])]

    risk_level = "Safe"
    reasons = []

    if isinstance(age, int) and age < 12:
        risk_level = "Use with caution"
        reasons.append("Child dose may be different.")
    if isinstance(age, int) and age >= 65:
        risk_level = "Use with caution"
        reasons.append("Older adults should confirm dose with doctor.")

    if "pregnant" in conditions:
        risk_level = "Risky"
        reasons.append("Pregnancy needs doctor advice before taking medicine.")
    if "liver disease" in conditions and "liver" in " ".join(medicine.get("serious_warnings", [])).lower():
        risk_level = "Risky"
        reasons.append("Liver condition may increase risk.")

    if not reasons:
        reasons.append("No major risk found in dummy check.")

    return {"result": risk_level, "reasons": reasons}


def make_reminder_schedule(frequency):
    text = frequency.lower()
    if "once" in text:
        return ["08:00 AM"]
    if "twice" in text or "1 to 3" in text:
        return ["08:00 AM", "08:00 PM"]
    return ["08:00 AM", "02:00 PM", "08:00 PM"]


def analyze_fake_medicine(packaging):
    has_manufacturer = bool(packaging.get("manufacturer"))
    has_batch = bool(packaging.get("batch_number"))
    has_expiry = bool(packaging.get("expiry_date"))
    spelling_error = bool(packaging.get("spelling_errors"))

    if has_manufacturer and has_batch and has_expiry and not spelling_error:
        return {"status": "Likely Genuine", "flag": "✅"}
    return {"status": "Possibly Fake", "flag": "⚠️"}


def build_history_summary(medicine_history):
    if not medicine_history:
        return {"summary": "No past medicine history provided.", "frequent_usage": []}

    count_map = {}
    for item in medicine_history:
        key = normalize_medicine_name(item)
        if key:
            count_map[key] = count_map.get(key, 0) + 1

    frequent = [name for name, count in count_map.items() if count > 1]
    return {
        "summary": f"Total medicines in history: {len(medicine_history)}",
        "frequent_usage": frequent,
    }


def chat_support_reply(question, medicine, language="english"):
    question_text = (question or "").lower()
    medicine_name = medicine.get("medicine_name", "this medicine")

    replies = {
        "english": {
            "headache": "This medicine may help if it is used for pain or fever. Check doctor advice for your condition.",
            "safe": "Safety depends on age, pregnancy, and health conditions. Please use the personalized check.",
            "default": f"For {medicine_name}, use it only as advised by doctor and label instructions.",
        },
        "hindi": {
            "headache": "अगर यह दवा दर्द या बुखार के लिए है तो मदद कर सकती है। अपनी स्थिति के लिए डॉक्टर की सलाह लें।",
            "safe": "सुरक्षा उम्र, गर्भावस्था और स्वास्थ्य स्थितियों पर निर्भर करती है। कृपया व्यक्तिगत जांच का उपयोग करें।",
            "default": f"{medicine_name} को केवल डॉक्टर की सलाह और लेबल निर्देश के अनुसार ही लें।",
        },
        "telugu": {
            "headache": "ఈ మందు నొప్పి లేదా జ్వరానికి అయితే సహాయపడవచ్చు. మీ పరిస్థితికి డాక్టర్ సలహా తీసుకోండి.",
            "safe": "సురక్షితత వయస్సు, గర్భధారణ, ఆరోగ్య పరిస్థితులపై ఆధారపడి ఉంటుంది. వ్యక్తిగత తనిఖీ ఉపయోగించండి.",
            "default": f"{medicine_name} ను డాక్టర్ సలహా మరియు లేబుల్ సూచనల ప్రకారం మాత్రమే వాడండి.",
        },
    }

    lang = language if language in replies else "english"
    messages = replies[lang]
    if "headache" in question_text:
        return messages["headache"]
    if "safe" in question_text:
        return messages["safe"]
    return messages["default"]


@app.route("/", methods=["GET", "POST"])
def login():
    lang = get_ui_language()
    if request.method == "POST":
        username = (request.form.get("username") or "").strip()
        password = (request.form.get("password") or "").strip()
        selected_lang = normalize_medicine_name(request.form.get("ui_language") or "english")
        if selected_lang in UI_TEXT:
            session["ui_lang"] = selected_lang
            lang = selected_lang
        if username and password:
            session["logged_in"] = True
            session["username"] = username
            return redirect(url_for("home"))
        error = t("login_error", lang)
    else:
        # Always show login first when opening the website.
        # Clear prior login session so user must login again.
        session.pop("logged_in", None)
        session.pop("username", None)
        error = ""

    return render_template_string(
        """
        <!doctype html>
        <html>
          <head>
            <title>{{ tx["login_title"] }}</title>
            <style>
              body {
                font-family: Arial, sans-serif;
                margin: 0;
                min-height: 100vh;
                display: grid;
                place-items: center;
                background: radial-gradient(circle at top right, #d9fff6 0%, #dbf3ff 50%, #efffff 100%);
              }
              .card {
                width: min(420px, 92vw);
                background: #fff;
                border: 1px solid #bce8ef;
                border-radius: 18px;
                padding: 24px;
                box-shadow: 0 18px 30px rgba(14, 145, 166, 0.15);
              }
              .logo {
                width: 62px;
                height: 62px;
                margin: 0 auto 10px;
                border-radius: 18px;
                background: linear-gradient(135deg, #1aaebf, #31c76b);
                color: #fff;
                display: grid;
                place-items: center;
                font-size: 26px;
                font-weight: bold;
              }
              h2 { text-align: center; margin: 6px 0 2px; color: #12434c; }
              p { text-align: center; color: #3f6f75; margin: 0 0 18px; }
              label { font-size: 14px; color: #184f56; }
              input {
                width: 100%;
                box-sizing: border-box;
                padding: 11px;
                border: 1px solid #9ed6de;
                border-radius: 10px;
                margin: 6px 0 12px;
              }
              button {
                width: 100%;
                border: none;
                border-radius: 10px;
                padding: 11px;
                color: #fff;
                cursor: pointer;
                background: linear-gradient(135deg, #1aaebf, #31c76b);
              }
              select {
                width: 100%;
                box-sizing: border-box;
                padding: 11px;
                border: 1px solid #9ed6de;
                border-radius: 10px;
                margin: 6px 0 12px;
              }
              .error { color: #c91e4f; font-size: 13px; margin-bottom: 10px; text-align: center; }
            </style>
          </head>
          <body>
            <form class="card" method="post" action="/">
              <div class="logo">✚</div>
              <h2>{{ tx["app_title"] }}</h2>
              <p>{{ tx["login_continue"] }}</p>
              {% if error %}<div class="error">{{ error }}</div>{% endif %}
              <label>{{ tx["lang"] }}</label>
              <select name="ui_language">
                <option value="english" {% if lang == "english" %}selected{% endif %}>English</option>
                <option value="hindi" {% if lang == "hindi" %}selected{% endif %}>Hindi</option>
                <option value="telugu" {% if lang == "telugu" %}selected{% endif %}>Telugu</option>
              </select>
              <label>{{ tx["username"] }}</label>
              <input name="username" placeholder="{{ tx['username'] }}">
              <label>{{ tx["password"] }}</label>
              <input name="password" type="password" placeholder="{{ tx['password'] }}">
              <button type="submit">{{ tx["login_btn"] }}</button>
            </form>
          </body>
        </html>
        """,
        tx=UI_TEXT.get(lang, UI_TEXT["english"]),
        error=error,
        lang=lang,
    )


@app.route("/scanner")
def home():
    lang = get_ui_language()
    return render_template_string(
        """
    <!doctype html>
    <html>
      <head>
        <title>{{ tx["app_title"] }}</title>
        <style>
          :root {
            --brand-1: #1aaebf;
            --brand-2: #31c76b;
            --brand-3: #27b3d8;
            --bg-soft: #eefdff;
            --card: #ffffff;
            --text: #103f47;
          }
          body {
            font-family: Arial, sans-serif;
            background: radial-gradient(circle at top right, #d9fff6 0%, #dbf3ff 50%, #efffff 100%);
            color: var(--text);
            max-width: 880px;
            margin: 32px auto;
            padding: 0 16px;
          }
          .brand {
            display: flex;
            align-items: center;
            gap: 12px;
            margin-bottom: 18px;
          }
          .logo {
            width: 44px;
            height: 44px;
            border-radius: 50%;
            background: linear-gradient(135deg, var(--brand-1), var(--brand-2));
            color: #fff;
            display: grid;
            place-items: center;
            font-size: 24px;
            font-weight: bold;
          }
          .card {
            background: var(--card);
            border: 1px solid #bce8ef;
            border-radius: 14px;
            padding: 18px;
            box-shadow: 0 10px 22px rgba(14, 145, 166, 0.12);
          }
          input, select, button {
            font-size: 14px;
            padding: 10px;
            border-radius: 8px;
            border: 1px solid #9ed6de;
            margin-top: 4px;
          }
          input, select {
            width: 100%;
            box-sizing: border-box;
          }
          button {
            background: linear-gradient(135deg, var(--brand-1), var(--brand-3));
            color: #fff;
            border: none;
            cursor: pointer;
            margin-top: 10px;
          }
          .hint {
            color: #3f6f75;
            font-size: 13px;
          }
        </style>
      </head>
      <body>
        <div class="brand">
          <div class="logo">💊</div>
          <div>
            <h2 style="margin: 0;">{{ tx["app_title"] }}</h2>
            <div class="hint">{{ tx["app_subtitle"] }}</div>
          </div>
        </div>
        <div style="text-align:right; margin-bottom: 10px;">
          <a href="/logout" style="color:#1aaebf; text-decoration:none; font-size:13px;">{{ tx["logout"] }}</a>
        </div>

        <form class="card" action="/scan" method="post" enctype="multipart/form-data">
          <label for="medicine_name">{{ tx["medicine_name"] }}</label><br>
          <input type="text" id="medicine_name" name="medicine_name" placeholder="{{ tx['medicine_name_ph'] }}"><br>
          <div class="hint">{{ tx["tip_name_or_image"] }}</div><br>

          <label for="medicine_image">{{ tx["upload_image"] }}</label><br>
          <input type="file" id="medicine_image" name="medicine_image" accept="image/*"><br>
          <div id="fileInfo" class="hint">{{ tx["no_file"] }}</div><br>

          <label for="language">{{ tx["lang"] }}</label><br>
          <select id="language" name="language">
            <option value="english" {% if lang == "english" %}selected{% endif %}>English</option>
            <option value="hindi" {% if lang == "hindi" %}selected{% endif %}>Hindi</option>
            <option value="telugu" {% if lang == "telugu" %}selected{% endif %}>Telugu</option>
          </select><br><br>

          <label for="age">{{ tx["age"] }}</label><br>
          <input type="number" id="age" name="age" placeholder="{{ tx['age_ph'] }}"><br><br>

          <label for="conditions">{{ tx["conditions"] }}</label><br>
          <input type="text" id="conditions" name="conditions" placeholder="{{ tx['conditions_ph'] }}"><br><br>

          <label for="question">{{ tx["question"] }}</label><br>
          <input type="text" id="question" name="question" placeholder="{{ tx['question_ph'] }}"><br><br>

          <button type="submit">{{ tx["scan_btn"] }}</button>
        </form>

        <script>
          const imageInput = document.getElementById("medicine_image");
          const fileInfo = document.getElementById("fileInfo");

          imageInput.addEventListener("change", () => {
            const file = imageInput.files[0];
            fileInfo.textContent = file ? `Selected: ${file.name}` : "{{ tx['no_file'] }}";
          });
        </script>
      </body>
    </html>
    """,
        tx=UI_TEXT.get(lang, UI_TEXT["english"]),
        lang=lang,
    )


@app.route("/scan", methods=["POST"])
def scan():
    is_json = request.is_json
    if is_json:
        payload = request.get_json(silent=True) or {}
        medicine_name_input = payload.get("medicine_name")
        scanned_input = payload.get("scanned_input", {})
        uploaded_file_name = scanned_input.get("uploaded_file_name", "")
        language = normalize_medicine_name(payload.get("language") or "english")
        profile = payload.get("profile", {})
        question = payload.get("question", "")
        medicine_history = payload.get("medicine_history", [])
        packaging_info = payload.get("packaging_info", {})
    else:
        medicine_name_input = request.form.get("medicine_name", "")
        uploaded_file = request.files.get("medicine_image")
        uploaded_file_name = uploaded_file.filename if uploaded_file else ""
        language = normalize_medicine_name(request.form.get("language") or "english")
        if language in UI_TEXT:
            session["ui_lang"] = language
        raw_age = request.form.get("age", "").strip()
        conditions_raw = request.form.get("conditions", "")
        profile = {
            "age": int(raw_age) if raw_age.isdigit() else None,
            "gender": "not specified",
            "health_conditions": [c.strip() for c in conditions_raw.split(",") if c.strip()],
        }
        question = request.form.get("question", "")
        medicine_history = ["paracetamol", "dolo 650", "paracetamol"]
        packaging_info = {
            "manufacturer": "Dummy Pharma",
            "batch_number": "B123",
            "expiry_date": "12/2027",
            "spelling_errors": False,
        }

    medicine_key = normalize_medicine_name(medicine_name_input)
    upload_key = normalize_medicine_name(uploaded_file_name)

    # If user leaves medicine name blank, try identifying from uploaded file name.
    if not medicine_key and upload_key:
        for key in MEDICINE_DATA:
            if key in upload_key:
                medicine_key = key
                medicine_name_input = MEDICINE_DATA[key]["medicine_name"]
                break

    if not medicine_key:
        error_msg = "medicine_name is required (or upload a file that includes medicine name in filename)"
        if is_json:
            return jsonify({"error": error_msg}), 400
        return render_template_string(
            """
            <!doctype html>
            <html><body style="font-family: Arial; padding: 30px;">
            <h2>Scan Failed</h2>
            <p>{{ error_msg }}</p>
            <a href="/">Go back</a>
            </body></html>
            """,
            error_msg=error_msg,
        ), 400

    medicine = MEDICINE_DATA.get(
        medicine_key,
        {
            "medicine_name": medicine_name_input or "Unknown",
            "purpose": "No dummy data found for this medicine yet.",
            "type": "Unknown",
            "simple_explanation": "This medicine data is not available in dummy database.",
            "side_effects": ["No dummy side effects available."],
            "serious_warnings": ["⚠️ Not enough information. Please ask a doctor."],
            "avoid_for": ["❌ Unknown - consult doctor first"],
            "food_alcohol": "Avoid alcohol until confirmed by doctor.",
            "dosage_guidance": "Do not self-medicate without proper guidance.",
            "frequency": "As advised by doctor",
            "generic_alternatives": [],
            "price_range_inr": "Not available",
        },
    )

    personalized = check_personalized_safety(medicine, profile)
    history_summary = build_history_summary(medicine_history)
    fake_check = analyze_fake_medicine(packaging_info) if packaging_info else {"status": "Not checked", "flag": ""}
    reminders = make_reminder_schedule(medicine.get("frequency", ""))

    response = {
        "medicine_identification": {
            "medicine_name": medicine["medicine_name"],
            "purpose": medicine["purpose"],
            "type": medicine["type"],
        },
        "simple_explanation": medicine["simple_explanation"],
        "safety_alerts": {
            "common_side_effects": medicine["side_effects"],
            "serious_warnings": [f"⚠️ {item}" for item in medicine["serious_warnings"]],
            "who_should_not_take": [f"❌ {item}" for item in medicine["avoid_for"]],
            "food_or_alcohol_restrictions": medicine["food_alcohol"],
        },
        "personalized_suggestion": {
            "profile_used": profile,
            "safety_result": translate_text(personalized["result"], language),
            "notes": personalized["reasons"],
        },
        "dosage_and_usage": {
            "when_to_take": "Usually after food for better comfort.",
            "frequency": medicine["frequency"],
            "general_guidance": medicine["dosage_guidance"],
            "disclaimer": translate_text("Always follow doctor’s advice.", language),
        },
        "medicine_reminder_support": {
            "suggested_timings": reminders,
        },
        "medicine_history_tracking": history_summary,
        "alternative_medicines": medicine["generic_alternatives"],
        "price_comparison_india": {
            "estimated_price_range": medicine["price_range_inr"],
            "budget_tip": "Generic versions are usually more affordable.",
        },
        "fake_medicine_detection": {
            "result": f"{translate_text(fake_check['status'], language)} {fake_check['flag']}".strip(),
            "check_based_on": packaging_info if packaging_info else "No packaging data provided.",
        },
        "chat_support_mode": {
            "question": question,
            "answer": chat_support_reply(question, medicine, language) if question else "No question asked.",
        },
        "uploaded_scan_file": uploaded_file_name or "Not provided",
        "language": language,
    }

    if is_json:
        return jsonify(response)

    ui_lang = get_ui_language()
    tx = UI_TEXT.get(ui_lang, UI_TEXT["english"])
    return render_template_string(
        """
        <!doctype html>
        <html>
          <head>
            <title>{{ tx["scan_result"] }}</title>
            <style>
              body {
                font-family: Arial, sans-serif;
                background: radial-gradient(circle at top right, #d9fff6 0%, #dbf3ff 50%, #efffff 100%);
                color: #103f47;
                max-width: 900px;
                margin: 24px auto;
                padding: 0 16px 24px;
              }
              .card {
                background: #fff;
                border: 1px solid #bce8ef;
                border-radius: 16px;
                padding: 18px;
                box-shadow: 0 12px 24px rgba(14, 145, 166, 0.14);
                margin-bottom: 16px;
              }
              .pill {
                display: inline-block;
                padding: 5px 11px;
                border-radius: 999px;
                background: #dff8fb;
                color: #187e8c;
                font-size: 12px;
                margin-right: 8px;
              }
              h2, h3 { margin: 8px 0; }
              ul { margin: 8px 0; }
              .warn { color: #b94700; }
              .danger { color: #c62054; }
              .safe { color: #0e8a5b; font-weight: bold; }
              .actions a {
                text-decoration: none;
                color: #fff;
                background: linear-gradient(135deg, #1aaebf, #31c76b);
                padding: 10px 14px;
                border-radius: 8px;
                display: inline-block;
                margin-right: 8px;
              }
              .hero {
                display: flex;
                justify-content: space-between;
                align-items: center;
                margin-bottom: 14px;
              }
              .logo {
                width: 54px;
                height: 54px;
                border-radius: 16px;
                display: grid;
                place-items: center;
                color: #fff;
                font-size: 24px;
                background: linear-gradient(135deg, #1aaebf, #31c76b);
              }
              .chat-row {
                display: flex;
                gap: 8px;
              }
              .chat-row input {
                flex: 1;
                border: 1px solid #9ed6de;
                border-radius: 8px;
                padding: 10px;
              }
              .chat-row button {
                border: none;
                border-radius: 8px;
                color: #fff;
                background: linear-gradient(135deg, #1aaebf, #31c76b);
                padding: 10px 14px;
                cursor: pointer;
              }
              #chatAnswer {
                margin-top: 10px;
                color: #1b5d65;
              }
            </style>
          </head>
          <body>
            <div class="hero">
              <div style="display:flex; gap:10px; align-items:center;">
                <div class="logo">✚</div>
                <div>
                  <h2 style="margin:0;">{{ tx["scan_result"] }}</h2>
                  <div style="font-size:13px; color:#3f6f75;">{{ tx["app_subtitle"] }}</div>
                </div>
              </div>
              <div style="font-size:13px; color:#3f6f75;">User: {{ username }}</div>
            </div>
            <div class="card">
              <span class="pill">{{ tx["scan_complete"] }}</span>
              <h2>{{ response["medicine_identification"]["medicine_name"] }}</h2>
              <p><strong>{{ tx["purpose"] }}:</strong> {{ response["medicine_identification"]["purpose"] }}</p>
              <p><strong>{{ tx["type"] }}:</strong> {{ response["medicine_identification"]["type"] }}</p>
              <p><strong>{{ tx["simple_explanation"] }}:</strong> {{ response["simple_explanation"] }}</p>
            </div>

            <div class="card">
              <h3>{{ tx["safety_alerts"] }}</h3>
              <p><strong>{{ tx["common_side_effects"] }}:</strong></p>
              <ul>{% for item in response["safety_alerts"]["common_side_effects"] %}<li>{{ item }}</li>{% endfor %}</ul>
              <p class="warn"><strong>{{ tx["serious_warnings"] }}:</strong></p>
              <ul>{% for item in response["safety_alerts"]["serious_warnings"] %}<li>{{ item }}</li>{% endfor %}</ul>
              <p class="danger"><strong>{{ tx["who_should_not_take"] }}:</strong></p>
              <ul>{% for item in response["safety_alerts"]["who_should_not_take"] %}<li>{{ item }}</li>{% endfor %}</ul>
            </div>

            <div class="card">
              <h3>{{ tx["personalized_suggestion"] }}</h3>
              <p><strong>{{ tx["result"] }}:</strong> <span class="safe">{{ response["personalized_suggestion"]["safety_result"] }}</span></p>
              <ul>{% for item in response["personalized_suggestion"]["notes"] %}<li>{{ item }}</li>{% endfor %}</ul>
            </div>

            <div class="card">
              <h3>{{ tx["dosage_reminder"] }}</h3>
              <p><strong>{{ tx["when_to_take"] }}:</strong> {{ response["dosage_and_usage"]["when_to_take"] }}</p>
              <p><strong>{{ tx["frequency"] }}:</strong> {{ response["dosage_and_usage"]["frequency"] }}</p>
              <p><strong>{{ tx["guidance"] }}:</strong> {{ response["dosage_and_usage"]["general_guidance"] }}</p>
              <p><strong>{{ tx["disclaimer"] }}:</strong> {{ response["dosage_and_usage"]["disclaimer"] }}</p>
              <p><strong>{{ tx["suggested_timings"] }}:</strong> {{ response["medicine_reminder_support"]["suggested_timings"]|join(", ") }}</p>
            </div>

            <div class="card">
              <h3>{{ tx["alternatives_price"] }}</h3>
              <ul>
                {% for alt in response["alternative_medicines"] %}
                <li>{{ alt["name"] }} - {{ alt["note"] }}</li>
                {% endfor %}
              </ul>
              <p><strong>{{ tx["estimated_price"] }}:</strong> {{ response["price_comparison_india"]["estimated_price_range"] }}</p>
              <p><strong>{{ tx["fake_check"] }}:</strong> {{ response["fake_medicine_detection"]["result"] }}</p>
            </div>

            <div class="card">
              <h3>{{ tx["chat_box"] }}</h3>
              <div class="chat-row">
                <input id="chatQuestion" placeholder="{{ tx['chat_ph'] }}">
                <button type="button" id="chatSend">{{ tx["chat_send"] }}</button>
                <button type="button" id="chatMic">{{ tx["chat_mic"] }}</button>
                <button type="button" id="chatSpeak">{{ tx["chat_speak"] }}</button>
              </div>
              <div id="chatAnswer">{{ response["chat_support_mode"]["answer"] }}</div>
            </div>

            <div class="actions">
              <a href="/scanner">{{ tx["scan_another"] }}</a>
              <a href="/logout">{{ tx["logout"] }}</a>
            </div>
            <script>
              const btn = document.getElementById("chatSend");
              const micBtn = document.getElementById("chatMic");
              const speakBtn = document.getElementById("chatSpeak");
              const questionEl = document.getElementById("chatQuestion");
              const answerEl = document.getElementById("chatAnswer");
              const langMap = { english: "en-IN", hindi: "hi-IN", telugu: "te-IN" };
              const selectedLang = "{{ response['language'] }}";

              async function askQuestion(question) {
                const finalQuestion = (question || "").trim();
                if (!finalQuestion) return;
                answerEl.textContent = "{{ tx['thinking'] }}";
                const res = await fetch("/chat", {
                  method: "POST",
                  headers: { "Content-Type": "application/json" },
                  body: JSON.stringify({
                    medicine_name: "{{ response['medicine_identification']['medicine_name'] }}",
                    question: finalQuestion,
                    language: selectedLang
                  })
                });
                const data = await res.json();
                answerEl.textContent = data.answer || "{{ tx['no_answer'] }}";
              }

              btn.addEventListener("click", async () => {
                await askQuestion((questionEl.value || "").trim());
              });

              micBtn.addEventListener("click", () => {
                const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
                if (!SpeechRecognition) {
                  alert("{{ tx['voice_not_supported'] }}");
                  return;
                }
                const recognition = new SpeechRecognition();
                recognition.lang = langMap[selectedLang] || "en-IN";
                recognition.start();
                recognition.onresult = async (event) => {
                  const voiceText = event.results[0][0].transcript || "";
                  questionEl.value = voiceText;
                  await askQuestion(voiceText);
                };
              });

              speakBtn.addEventListener("click", () => {
                const text = (answerEl.textContent || "").trim();
                if (!text) return;
                const utterance = new SpeechSynthesisUtterance(text);
                utterance.lang = langMap[selectedLang] || "en-IN";
                window.speechSynthesis.cancel();
                window.speechSynthesis.speak(utterance);
              });
            </script>
          </body>
        </html>
        """,
        response=response,
        tx=tx,
        username=session.get("username", "Guest"),
    )


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/chat", methods=["POST"])
def chat():
    if not session.get("logged_in"):
        return jsonify({"error": "login required"}), 401
    payload = request.get_json(silent=True) or {}
    medicine_name = normalize_medicine_name(payload.get("medicine_name"))
    question = payload.get("question", "")
    language = normalize_medicine_name(payload.get("language") or get_ui_language())
    medicine = MEDICINE_DATA.get(medicine_name, {"medicine_name": payload.get("medicine_name", "Unknown")})
    return jsonify({"answer": chat_support_reply(question, medicine, language)})


if __name__ == "__main__":
    app.run(debug=True)
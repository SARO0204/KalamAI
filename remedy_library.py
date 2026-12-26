"""Offline Indian crop disease cards and practical treatment guidance."""

from copy import deepcopy
import math
import re
from typing import Dict, List, Literal, TypedDict


LocalizedText = Dict[str, str]


class DiseaseCard(TypedDict):
    id: str
    crop: str
    condition_type: Literal["healthy", "chlorosis", "necrosis"]
    name: LocalizedText
    symptoms: LocalizedText
    organic_treatment: LocalizedText
    chemical_treatment: LocalizedText
    prevention: LocalizedText


DISEASE_LIBRARY: List[DiseaseCard] = [
    {
        "id": "paddy_leaf_blast",
        "crop": "Paddy",
        "condition_type": "necrosis",
        "name": {
            "en": "Rice leaf blast",
            "ta": "நெல் இலைக் கருகல்",
            "hi": "धान का पत्ती झुलसा रोग",
        },
        "symptoms": {
            "en": "Spindle-shaped grey or brown spots with darker edges; lesions may join and dry the leaf.",
            "ta": "சாம்பல் அல்லது பழுப்பு நிறத்தில், கருமையான விளிம்புடன் நீளமான புள்ளிகள் தோன்றும்; புள்ளிகள் சேர்ந்து இலை காயலாம்.",
            "hi": "पत्तियों पर गहरे किनारों वाले धूसर या भूरे, लंबे धब्बे दिखते हैं; धब्बे मिलकर पत्ती सुखा सकते हैं।",
        },
        "organic_treatment": {
            "en": "Remove badly affected leaves and volunteer rice. For the next crop, use locally recommended resistant varieties and treat seed with a registered Trichoderma or Pseudomonas product at its label rate.",
            "ta": "மிகவும் பாதிக்கப்பட்ட இலைகளையும் தானாக முளைத்த நெல் செடிகளையும் அகற்றுங்கள். அடுத்த பயிருக்கு பரிந்துரைக்கப்பட்ட எதிர்ப்பு ரகத்தைத் தேர்ந்து, பதிவு செய்யப்பட்ட டிரைக்கோடெர்மா அல்லது சூடோமோனாஸ் விதை மருந்தை லேபிள் அளவில் பயன்படுத்துங்கள்.",
            "hi": "बहुत प्रभावित पत्तियाँ और स्वयं उगे धान के पौधे हटाएँ। अगली फसल में स्थानीय रूप से सुझाई गई प्रतिरोधी किस्म लें और पंजीकृत ट्राइकोडर्मा या स्यूडोमोनास बीज उपचार लेबल की मात्रा पर करें।",
        },
        "chemical_treatment": {
            "en": "Only after confirming blast, use a locally registered tricyclazole 75% WP product at the current label rate (commonly about 0.6 g/L water where the label permits). Wear protective gear, follow the label and pre-harvest interval, and do not spray near water.",
            "ta": "கருகல் நோய் உறுதியான பிறகே, உள்ளூரில் பதிவு செய்யப்பட்ட ட்ரைசைக்ளசோல் 75% WP-ஐ அதன் தற்போதைய லேபிள் அளவில் பயன்படுத்துங்கள் (அனுமதிக்கும் லேபிள்களில் பொதுவாக சுமார் 0.6 கிராம்/லிட்டர் நீர்). பாதுகாப்பு உடை அணிந்து, அறுவடைக்கு முந்தைய இடைவெளியையும் நீர்நிலை அருகே தெளிக்க வேண்டாமென்பதையும் பின்பற்றுங்கள்.",
            "hi": "रोग की पुष्टि के बाद ही स्थानीय रूप से पंजीकृत ट्राइसाइक्लाज़ोल 75% WP को मौजूदा लेबल मात्रा पर लें (जहाँ लेबल अनुमति दे, आम तौर पर लगभग 0.6 ग्राम/लीटर पानी)। सुरक्षा उपकरण पहनें, कटाई-पूर्व अंतराल मानें और जलस्रोत के पास छिड़काव न करें।",
        },
        "prevention": {
            "en": "Avoid excess nitrogen, keep a balanced crop stand, remove infected residue after harvest, and avoid carrying wet leaves between fields.",
            "ta": "அதிக நைட்ரஜன் உரத்தைத் தவிர்த்து, பயிரைச் சீராகப் பராமரிக்கவும். அறுவடைக்குப் பின் நோயுள்ள எச்சங்களை அகற்றி, ஈரமான இலைகளை வயல்களுக்கு இடையில் எடுத்துச் செல்ல வேண்டாம்.",
            "hi": "नाइट्रोजन की अधिक मात्रा न दें और फसल को संतुलित रखें। कटाई के बाद संक्रमित अवशेष हटाएँ और गीली पत्तियाँ एक खेत से दूसरे खेत न ले जाएँ।",
        },
    },
    {
        "id": "paddy_nitrogen_chlorosis",
        "crop": "Paddy",
        "condition_type": "chlorosis",
        "name": {
            "en": "Rice nitrogen yellowing",
            "ta": "நெல்லில் நைட்ரஜன் குறைவு மஞ்சளாதல்",
            "hi": "धान में नाइट्रोजन की कमी से पीलापन",
        },
        "symptoms": {
            "en": "Older leaves turn pale green or yellow, often starting at the tip; growth may be slow. Water stress and other nutrient problems can look similar.",
            "ta": "பழைய இலைகள் நுனியிலிருந்து வெளிர் பச்சை அல்லது மஞ்சளாக மாறலாம்; வளர்ச்சி மெதுவாகும். நீர் அழுத்தமும் வேறு ஊட்டச்சத்து குறைவும் இதேபோல் தோன்றலாம்.",
            "hi": "पुरानी पत्तियाँ अक्सर सिरों से हल्की हरी या पीली पड़ती हैं और बढ़वार धीमी हो सकती है। पानी की कमी या दूसरे पोषक तत्वों की कमी भी ऐसी दिख सकती है।",
        },
        "organic_treatment": {
            "en": "Check soil moisture and use mature compost or a locally recommended green manure. Confirm the nutrient problem before adding more nitrogen.",
            "ta": "மண்ணின் ஈரத்தைப் பார்த்து, நன்கு மக்கிய உரம் அல்லது உள்ளூர் பரிந்துரையிலான பசுந்தாள் உரம் பயன்படுத்துங்கள். நைட்ரஜன் சேர்ப்பதற்கு முன் குறைபாட்டை உறுதிப்படுத்துங்கள்.",
            "hi": "मिट्टी की नमी जाँचें और अच्छी तरह सड़ी खाद या स्थानीय सलाह के अनुसार हरी खाद दें। नाइट्रोजन बढ़ाने से पहले कमी की पुष्टि करें।",
        },
        "chemical_treatment": {
            "en": "After confirming nitrogen deficiency, a 1% urea foliar solution (10 g urea per litre of water) may be used only if permitted by local crop guidance. Test a few plants first; for soil application, follow the soil-test and state-recommended split dose.",
            "ta": "நைட்ரஜன் குறைவு உறுதியானால் மட்டுமே, உள்ளூர் பயிர் ஆலோசனை அனுமதித்தால் 1% யூரியா இலைத் தெளிப்பு (ஒரு லிட்டர் நீரில் 10 கிராம் யூரியா) பயன்படுத்தலாம். முதலில் சில செடிகளில் சோதிக்கவும்; மண்ணில் இடும் உரத்திற்கு மண் பரிசோதனை மற்றும் மாநிலப் பரிந்துரையைப் பின்பற்றுங்கள்.",
            "hi": "नाइट्रोजन की कमी की पुष्टि के बाद ही, स्थानीय फसल सलाह अनुमति दे तो 1% यूरिया घोल (एक लीटर पानी में 10 ग्राम यूरिया) पत्तियों पर दें। पहले कुछ पौधों पर जाँचें; मिट्टी में खाद की मात्रा मिट्टी-जाँच और राज्य की सलाह से तय करें।",
        },
        "prevention": {
            "en": "Use soil testing and split fertilizer applications at recommended crop stages. Do not apply urea into drainage water.",
            "ta": "மண் பரிசோதனை செய்து, பயிர் வளர்ச்சி நிலைகளுக்கு ஏற்ப உரத்தைப் பிரித்து இடுங்கள். வடிகால் நீரில் யூரியா சேர வேண்டாம்.",
            "hi": "मिट्टी की जाँच कराएँ और फसल की सुझाई गई अवस्थाओं पर खाद को बाँटकर दें। बहते या निकास के पानी में यूरिया न डालें।",
        },
    },
    {
        "id": "tomato_early_blight",
        "crop": "Tomato",
        "condition_type": "necrosis",
        "name": {
            "en": "Tomato early blight",
            "ta": "தக்காளி ஆரம்ப இலைக் கருகல்",
            "hi": "टमाटर का अगेती झुलसा रोग",
        },
        "symptoms": {
            "en": "Older leaves develop brown spots with target-like rings; yellowing may spread around the spots.",
            "ta": "பழைய இலைகளில் வட்ட வளையங்கள் கொண்ட பழுப்பு புள்ளிகள் தோன்றும்; புள்ளிகளைச் சுற்றி மஞ்சள் பரவலாம்.",
            "hi": "पुरानी पत्तियों पर गोल छल्लों जैसे भूरे धब्बे बनते हैं; धब्बों के आसपास पीलापन फैल सकता है।",
        },
        "organic_treatment": {
            "en": "Remove affected lower leaves and keep them out of the compost pile. Mulch the soil, water at the base, and use a registered Bacillus subtilis or other biological product at its label rate.",
            "ta": "பாதிக்கப்பட்ட கீழ் இலைகளை அகற்றி, உரக்குவியலில் போட வேண்டாம். மண்ணை மூடாக்கிட்டு, அடிப்பகுதியில் நீர் விடுங்கள்; பதிவு செய்யப்பட்ட பேசில்லஸ் சப்டிலிஸ் போன்ற உயிரியல் தயாரிப்பை லேபிள் அளவில் பயன்படுத்துங்கள்.",
            "hi": "प्रभावित निचली पत्तियाँ हटाकर खाद के ढेर से दूर रखें। मिट्टी पर मल्च बिछाएँ, जड़ों में पानी दें और पंजीकृत बैसिलस सब्टिलिस जैसे जैविक उत्पाद को लेबल मात्रा पर लें।",
        },
        "chemical_treatment": {
            "en": "For confirmed fungal early blight, a locally registered mancozeb 75% WP product is commonly used around 2 g/L water where its label allows. Follow the current label, protective-equipment instructions, and pre-harvest interval.",
            "ta": "பூஞ்சை ஆரம்பக் கருகல் உறுதியானால், லேபிள் அனுமதிக்கும் இடங்களில் பதிவு செய்யப்பட்ட மான்கோசெப் 75% WP சுமார் 2 கிராம்/லிட்டர் நீர் அளவில் பொதுவாகப் பயன்படுத்தப்படுகிறது. தற்போதைய லேபிள், பாதுகாப்பு உபகரணங்கள் மற்றும் அறுவடைக்கு முந்தைய இடைவெளியைப் பின்பற்றுங்கள்.",
            "hi": "फफूंद से होने वाले अगेती झुलसे की पुष्टि पर, लेबल अनुमति दे तो स्थानीय रूप से पंजीकृत मैनकोज़ेब 75% WP आम तौर पर लगभग 2 ग्राम/लीटर पानी पर दिया जाता है। मौजूदा लेबल, सुरक्षा उपकरण और कटाई-पूर्व अंतराल मानें।",
        },
        "prevention": {
            "en": "Rotate away from tomato and potato, stake plants for airflow, avoid wetting leaves, and remove crop debris after harvest.",
            "ta": "தக்காளி, உருளைக்கிழங்கு அல்லாத பயிர்களுடன் சுழற்சி செய்யுங்கள். காற்றோட்டத்திற்குச் செடிகளைக் கட்டி, இலைகளை நனைக்காமல் நீர் விட்டு, அறுவடைக்குப் பின் எச்சங்களை அகற்றுங்கள்.",
            "hi": "टमाटर और आलू से अलग फसल चक्र अपनाएँ। हवा के लिए पौधों को सहारा दें, पत्तियाँ गीली किए बिना पानी दें और कटाई के बाद अवशेष हटाएँ।",
        },
    },
    {
        "id": "tomato_bacterial_leaf_spot",
        "crop": "Tomato",
        "condition_type": "necrosis",
        "name": {
            "en": "Tomato bacterial leaf spot",
            "ta": "தக்காளி பாக்டீரியா இலைப்புள்ளி",
            "hi": "टमाटर का जीवाणु पत्ती धब्बा",
        },
        "symptoms": {
            "en": "Small dark, sometimes water-soaked spots appear on leaves; fruit may show raised scabby spots. Visual checks alone cannot confirm bacteria.",
            "ta": "இலைகளில் சிறிய கருமையான, சில நேரம் நீர் ஊறியதுபோன்ற புள்ளிகள் தோன்றும்; காய்களில் சொரசொரப்பான புள்ளிகள் வரலாம். பார்வையால் மட்டும் பாக்டீரியாவை உறுதிப்படுத்த முடியாது.",
            "hi": "पत्तियों पर छोटे गहरे, कभी-कभी पानी जैसे धब्बे दिखते हैं; फलों पर उभरे खुरदरे धब्बे हो सकते हैं। केवल देखकर जीवाणु की पुष्टि नहीं की जा सकती।",
        },
        "organic_treatment": {
            "en": "Remove badly affected plants and do not handle plants while wet. Clean tools, use clean seed, and ask a local extension officer about a registered Pseudomonas or Bacillus biological product.",
            "ta": "மிகவும் பாதிக்கப்பட்ட செடிகளை அகற்றி, ஈரமான செடிகளைத் தொட வேண்டாம். கருவிகளைச் சுத்தம் செய்து, சுத்தமான விதை பயன்படுத்துங்கள்; பதிவு செய்யப்பட்ட சூடோமோனாஸ் அல்லது பேசில்லஸ் உயிரியல் தயாரிப்பு பற்றி வேளாண் அலுவலரிடம் கேளுங்கள்.",
            "hi": "बहुत प्रभावित पौधे हटाएँ और गीले पौधों को न छुएँ। औज़ार साफ़ रखें, स्वच्छ बीज लें और पंजीकृत स्यूडोमोनास या बैसिलस जैविक उत्पाद के लिए कृषि अधिकारी से पूछें।",
        },
        "chemical_treatment": {
            "en": "There is no reliable curative spray for bacterial spot. A locally registered copper oxychloride 50% WP protectant (often about 2.5 g/L where the label permits) may reduce spread, but cannot cure infected tissue. Follow the label and avoid repeated excessive copper use.",
            "ta": "பாக்டீரியா இலைப்புள்ளியை குணப்படுத்தும் உறுதியான தெளிப்பு இல்லை. பதிவு செய்யப்பட்ட காப்பர் ஆக்ஸிகுளோரைடு 50% WP பாதுகாப்பு மருந்து (லேபிள் அனுமதித்தால் பொதுவாக சுமார் 2.5 கிராம்/லிட்டர்) பரவலைக் குறைக்கலாம்; பாதித்த திசுவைக் குணப்படுத்தாது. லேபிளைப் பின்பற்றி, காப்பரை மீண்டும் மீண்டும் அதிகமாகப் பயன்படுத்த வேண்டாம்.",
            "hi": "जीवाणु धब्बे को ठीक करने वाला भरोसेमंद छिड़काव नहीं है। पंजीकृत कॉपर ऑक्सीक्लोराइड 50% WP (लेबल अनुमति दे तो अक्सर लगभग 2.5 ग्राम/लीटर) फैलाव घटा सकता है, पर संक्रमित ऊतक ठीक नहीं करता। लेबल मानें और बार-बार अधिक कॉपर न डालें।",
        },
        "prevention": {
            "en": "Start with clean seed and healthy transplants, rotate crops, avoid overhead irrigation, and sanitize tools between rows.",
            "ta": "சுத்தமான விதை மற்றும் ஆரோக்கியமான நாற்றுகளைப் பயன்படுத்தி, பயிர் சுழற்சி செய்யுங்கள். மேலிருந்து நீர் தெளிப்பதைத் தவிர்த்து, வரிசைகளுக்கு இடையில் கருவிகளைச் சுத்தம் செய்யுங்கள்.",
            "hi": "स्वच्छ बीज और स्वस्थ पौध लगाएँ, फसल चक्र अपनाएँ, ऊपर से पानी देने से बचें और कतारों के बीच औज़ार साफ़ करें।",
        },
    },
    {
        "id": "general_bacterial_leaf_spot",
        "crop": "General",
        "condition_type": "necrosis",
        "name": {
            "en": "Bacterial leaf spot (confirm locally)",
            "ta": "பாக்டீரியா இலைப்புள்ளி (உள்ளூரில் உறுதிப்படுத்தவும்)",
            "hi": "जीवाणु पत्ती धब्बा (स्थानीय पुष्टि करें)",
        },
        "symptoms": {
            "en": "Small dark or water-soaked leaf spots may appear. Several diseases look similar in photos, so visual classification is not confirmation.",
            "ta": "சிறிய கருமையான அல்லது நீர் ஊறியதுபோன்ற இலைப்புள்ளிகள் தோன்றலாம். பல நோய்கள் படத்தில் ஒரேபோல் தெரியும்; பார்வை வகைப்படுத்தல் உறுதி அல்ல.",
            "hi": "छोटे गहरे या पानी जैसे पत्ती के धब्बे दिख सकते हैं। कई रोग तस्वीर में एक जैसे लगते हैं, इसलिए दृश्य पहचान पुष्टि नहीं है।",
        },
        "organic_treatment": {
            "en": "Avoid handling wet plants, remove severely affected leaves, sanitize tools, and use clean seed. Ask a local extension officer about a crop-appropriate registered biological product.",
            "ta": "ஈரமான செடிகளைத் தொடாமல், மிகவும் பாதிக்கப்பட்ட இலைகளை அகற்றி, கருவிகளைச் சுத்தம் செய்து, சுத்தமான விதையைப் பயன்படுத்துங்கள். பயிருக்கு ஏற்ற பதிவு செய்யப்பட்ட உயிரியல் தயாரிப்பைப் பற்றி உள்ளூர் வேளாண் அலுவலரிடம் கேளுங்கள்.",
            "hi": "गीले पौधों को न छुएँ, बहुत प्रभावित पत्तियाँ हटाएँ, औज़ार साफ़ करें और स्वच्छ बीज लें। फसल के लिए उपयुक्त पंजीकृत जैविक उत्पाद हेतु स्थानीय कृषि अधिकारी से पूछें।",
        },
        "chemical_treatment": {
            "en": "There is no dependable curative spray for bacterial leaf spot. If locally confirmed, a crop-registered copper protectant may reduce spread at its label rate; it cannot cure infected tissue. Follow the label and avoid repeated excessive copper use.",
            "ta": "பாக்டீரியா இலைப்புள்ளியை குணப்படுத்தும் உறுதியான தெளிப்பு இல்லை. உள்ளூரில் உறுதியானால், பயிருக்குப் பதிவு செய்யப்பட்ட காப்பர் பாதுகாப்பு மருந்து லேபிள் அளவில் பரவலைக் குறைக்கலாம்; பாதித்த திசுவைக் குணப்படுத்தாது. லேபிளைப் பின்பற்றி, காப்பரை மீண்டும் மீண்டும் அதிகமாகப் பயன்படுத்த வேண்டாம்.",
            "hi": "जीवाणु पत्ती धब्बे का भरोसेमंद उपचारात्मक छिड़काव नहीं है। स्थानीय पुष्टि पर फसल के लिए पंजीकृत कॉपर रक्षक लेबल मात्रा में फैलाव घटा सकता है, पर संक्रमित ऊतक ठीक नहीं करता। लेबल मानें और कॉपर का बार-बार अधिक उपयोग न करें।",
        },
        "prevention": {
            "en": "Use clean seed and transplants, rotate crops, avoid overhead irrigation, and clean tools between plants. Confirm diagnosis before applying any spray.",
            "ta": "சுத்தமான விதை மற்றும் நாற்றுகளைப் பயன்படுத்தி, பயிர் சுழற்சி செய்து, மேல்நீர் பாசனத்தைத் தவிர்த்து, செடிகளுக்கு இடையில் கருவிகளைச் சுத்தம் செய்யுங்கள். தெளிப்பதற்கு முன் நோயை உறுதிப்படுத்துங்கள்.",
            "hi": "स्वच्छ बीज और पौधे लें, फसल चक्र अपनाएँ, ऊपर से पानी देने से बचें और पौधों के बीच औज़ार साफ़ करें। छिड़काव से पहले रोग की पुष्टि करें।",
        },
    },
    {
        "id": "general_chewing_pest_damage",
        "crop": "General",
        "condition_type": "necrosis",
        "name": {
            "en": "Chewing pest / caterpillar damage",
            "ta": "இலைகளைத் தின்னும் புழு சேதம்",
            "hi": "पत्ती खाने वाले कीट / इल्ली से नुकसान",
        },
        "symptoms": {
            "en": "Irregular holes or ragged leaf edges may indicate caterpillars, beetles, or cabbage worms. Check leaf undersides for eggs, larvae, and droppings; a photo alone cannot identify the pest.",
            "ta": "ஒழுங்கற்ற துளைகள் அல்லது கிழிந்த இலை ஓரங்கள் புழு, வண்டு அல்லது முட்டைக்கோஸ் புழுவைக் குறிக்கலாம். முட்டை, புழு மற்றும் கழிவுகளுக்கு இலைகளின் கீழ்ப்புறத்தைப் பாருங்கள்; படம் மட்டும் பூச்சியை உறுதிப்படுத்தாது.",
            "hi": "अनियमित छेद या फटे पत्ती-किनारे इल्ली, भृंग या पत्ता-गोभी के कीट का संकेत हो सकते हैं। पत्तियों के नीचे अंडे, लार्वा और मल देखें; केवल तस्वीर से कीट की पुष्टि नहीं होती।",
        },
        "organic_treatment": {
            "en": "Hand-pick and destroy eggs and larvae where practical. For young caterpillars, use a registered Bacillus thuringiensis var. kurstaki (Bt/Btk) product at its crop-label rate. A registered neem-based product may also be used at its label rate; apply at dusk and avoid flowers and pollinators.",
            "ta": "முடிந்தால் முட்டைகளையும் புழுக்களையும் கையால் சேகரித்து அழிக்கவும். இளம் புழுக்களுக்கு, பயிரின் லேபிள் அளவில் பதிவு செய்யப்பட்ட பேசில்லஸ் துரிஞ்சியென்சிஸ் வர். குர்ஸ்டாகி (Bt/Btk) தயாரிப்பைப் பயன்படுத்துங்கள். பதிவு செய்யப்பட்ட வேப்பம் சார்ந்த தயாரிப்பையும் லேபிள் அளவில் மாலையில் தெளித்து, பூக்களையும் மகரந்தச் சேர்க்கையாளர்களையும் தவிர்க்கவும்.",
            "hi": "जहाँ संभव हो अंडे और इल्ली हाथ से चुनकर नष्ट करें। छोटी इल्लियों के लिए फसल-लेबल मात्रा पर पंजीकृत बैसिलस थुरिन्जिएंसिस वर. कुर्स्टाकी (Bt/Btk) उत्पाद लें। पंजीकृत नीम-आधारित उत्पाद भी लेबल मात्रा पर शाम को दें और फूलों व परागणकर्ताओं पर छिड़काव न करें।",
        },
        "chemical_treatment": {
            "en": "If feeding is severe and the pest is confirmed, use only a selective caterpillar product registered for that crop (such as chlorantraniliprole where locally registered), strictly at the current label rate. Wear protective equipment, observe the pre-harvest interval, and avoid spraying open flowers or active pollinators.",
            "ta": "சேதம் அதிகமாகவும் பூச்சி உறுதியாகவும் இருந்தால், அந்தப் பயிருக்குப் பதிவு செய்யப்பட்ட தேர்ந்தெடுத்த புழு மருந்தை (உள்ளூரில் பதிவு செய்யப்பட்டிருந்தால் குளோரான்ட்ரானிலிப்ரோல் போன்றது) தற்போதைய லேபிள் அளவில் மட்டும் பயன்படுத்துங்கள். பாதுகாப்பு உடை அணிந்து, அறுவடை இடைவெளியைப் பின்பற்றி, திறந்த பூக்கள் அல்லது செயலில் உள்ள மகரந்தச் சேர்க்கையாளர்களின் மீது தெளிக்க வேண்டாம்.",
            "hi": "यदि नुकसान गंभीर हो और कीट की पुष्टि हो, तो उस फसल के लिए पंजीकृत चुनिंदा इल्ली-नियंत्रक उत्पाद (स्थानीय पंजीकरण होने पर क्लोरैन्ट्रानिलिप्रोल) केवल मौजूदा लेबल मात्रा पर लें। सुरक्षा उपकरण पहनें, कटाई-पूर्व अंतराल मानें और खुले फूलों या सक्रिय परागणकर्ताओं पर छिड़काव न करें।",
        },
        "prevention": {
            "en": "Inspect leaf undersides and field edges regularly, remove crop residues and nearby weed hosts, use insect netting on young crops where practical, and conserve natural predators by avoiding unnecessary broad-spectrum sprays.",
            "ta": "இலைகளின் கீழ்ப்புறத்தையும் வயல் ஓரங்களையும் அடிக்கடி பாருங்கள்; பயிர் எச்சங்களையும் அருகிலுள்ள களைத் தாவரங்களையும் அகற்றுங்கள். சாத்தியமான இடங்களில் இளம் பயிர்களுக்கு பூச்சி வலையைப் பயன்படுத்தி, தேவையற்ற பரந்த-விளைவு தெளிப்புகளைத் தவிர்த்து இயற்கை எதிரிகளைப் பாதுகாக்கவும்.",
            "hi": "पत्तियों के नीचे और खेत की मेड़ों पर नियमित जाँच करें; फसल-अवशेष और आसपास के खरपतवार हटाएँ। संभव हो तो छोटी फसल पर कीट-जाली लगाएँ और अनावश्यक व्यापक कीटनाशक से बचकर प्राकृतिक शत्रुओं को सुरक्षित रखें।",
        },
    },
    {
        "id": "banana_sigatoka",
        "crop": "Banana",
        "condition_type": "necrosis",
        "name": {
            "en": "Banana Sigatoka leaf spot",
            "ta": "வாழை சிகடோகா இலைப்புள்ளி",
            "hi": "केले का सिगाटोका पत्ती धब्बा",
        },
        "symptoms": {
            "en": "Narrow yellow streaks grow into brown or black leaf spots; severe damage dries leaves and reduces green leaf area.",
            "ta": "மெல்லிய மஞ்சள் கோடுகள் பழுப்பு அல்லது கருப்பு புள்ளிகளாக மாறும்; கடுமையான பாதிப்பில் இலைகள் காய்ந்து பச்சைப் பகுதி குறையும்.",
            "hi": "पतली पीली धारियाँ बढ़कर भूरे या काले धब्बे बनती हैं; गंभीर स्थिति में पत्तियाँ सूखती हैं और हरा भाग घटता है।",
        },
        "organic_treatment": {
            "en": "Cut off only heavily spotted leaves and remove them from the plantation. Keep drainage clear and use a locally registered Trichoderma or Bacillus biological product according to its label.",
            "ta": "அதிக புள்ளிகள் உள்ள இலைகளை மட்டும் வெட்டி தோட்டத்திலிருந்து அகற்றுங்கள். வடிகால் சரியாக இருக்கட்டும்; பதிவு செய்யப்பட்ட டிரைக்கோடெர்மா அல்லது பேசில்லஸ் உயிரியல் தயாரிப்பை லேபிள் வழிப்படி பயன்படுத்துங்கள்.",
            "hi": "बहुत धब्बेदार पत्तियाँ ही काटकर बाग़ से बाहर हटाएँ। जलनिकास ठीक रखें और पंजीकृत ट्राइकोडर्मा या बैसिलस जैविक उत्पाद लेबल के अनुसार लें।",
        },
        "chemical_treatment": {
            "en": "After local confirmation, a registered mancozeb 75% WP protectant is commonly applied around 2 g/L water where its label permits. Rotate only label-approved modes of action, observe the pre-harvest interval, and protect workers and waterways.",
            "ta": "உள்ளூர் நிபுணர் உறுதிப்படுத்திய பிறகு, லேபிள் அனுமதித்தால் பதிவு செய்யப்பட்ட மான்கோசெப் 75% WP சுமார் 2 கிராம்/லிட்டர் நீரில் பாதுகாப்பு மருந்தாகப் பயன்படுத்தலாம். லேபிள் அனுமதிக்கும் மருந்து வகைகளை மட்டும் மாற்றிப் பயன்படுத்தி, அறுவடை இடைவெளி, தொழிலாளர் மற்றும் நீர்நிலை பாதுகாப்பைப் பின்பற்றுங்கள்.",
            "hi": "स्थानीय पुष्टि के बाद, लेबल अनुमति दे तो पंजीकृत मैनकोज़ेब 75% WP को आम तौर पर लगभग 2 ग्राम/लीटर पानी पर सुरक्षात्मक रूप से लगाया जाता है। केवल लेबल-अनुमोदित दवा समूह बदलें, कटाई-पूर्व अंतराल मानें और मज़दूरों व जलस्रोतों की सुरक्षा करें।",
        },
        "prevention": {
            "en": "Maintain spacing and drainage, remove badly infected leaves, avoid excess nitrogen, and keep tools clean between plants.",
            "ta": "செடிகளுக்கு இடைவெளியும் நல்ல வடிகாலும் வைத்திருங்கள். மிகவும் பாதித்த இலைகளை அகற்றி, அதிக நைட்ரஜனைத் தவிர்த்து, செடிகளுக்கு இடையில் கருவிகளைச் சுத்தம் செய்யுங்கள்.",
            "hi": "पौधों में उचित दूरी और जलनिकास रखें। बहुत संक्रमित पत्तियाँ हटाएँ, नाइट्रोजन अधिक न दें और पौधों के बीच औज़ार साफ़ रखें।",
        },
    },
    {
        "id": "cotton_bacterial_blight",
        "crop": "Cotton",
        "condition_type": "necrosis",
        "name": {
            "en": "Cotton bacterial blight",
            "ta": "பருத்தி பாக்டீரியா இலைக்கருகல்",
            "hi": "कपास का जीवाणु अंगमारी रोग",
        },
        "symptoms": {
            "en": "Angular dark or water-soaked leaf spots may be bounded by veins; stems or bolls can also develop dark lesions.",
            "ta": "நரம்புகளால் வரையறுக்கப்பட்ட கோண வடிவ கருமையான அல்லது நீர் ஊறிய புள்ளிகள் தோன்றலாம்; தண்டு அல்லது காய்களிலும் கரும்புள்ளிகள் வரலாம்.",
            "hi": "नसों से घिरे कोणीय गहरे या पानी जैसे धब्बे दिख सकते हैं; तने या टिंडों पर भी गहरे घाव हो सकते हैं।",
        },
        "organic_treatment": {
            "en": "Use clean, locally recommended seed; remove infected crop residue after harvest and avoid moving through wet cotton. Ask an extension officer about registered Pseudomonas biological seed treatment.",
            "ta": "சுத்தமான, உள்ளூர் பரிந்துரையிலான விதையைப் பயன்படுத்துங்கள். அறுவடைக்குப் பின் பாதித்த எச்சங்களை அகற்றி, ஈரமான பருத்திச் செடிகளுக்குள் நடப்பதைத் தவிர்க்கவும். பதிவு செய்யப்பட்ட சூடோமோனாஸ் விதை நேர்த்தி பற்றி வேளாண் அலுவலரிடம் கேளுங்கள்.",
            "hi": "स्वच्छ और स्थानीय रूप से सुझाया गया बीज लें। कटाई के बाद संक्रमित अवशेष हटाएँ और गीली कपास में चलने से बचें। पंजीकृत स्यूडोमोनास बीज उपचार के लिए कृषि अधिकारी से पूछें।",
        },
        "chemical_treatment": {
            "en": "Bacterial blight has no dependable curative spray. If an agronomist confirms the diagnosis and the local label permits, copper oxychloride 50% WP (often around 2.5 g/L water) may be used as a protectant; follow the label and avoid excessive repeat applications.",
            "ta": "பாக்டீரியா கருகலுக்கு நம்பகமான குணப்படுத்தும் தெளிப்பு இல்லை. வேளாண் நிபுணர் உறுதி செய்து உள்ளூர் லேபிள் அனுமதித்தால், காப்பர் ஆக்ஸிகுளோரைடு 50% WP (பொதுவாக சுமார் 2.5 கிராம்/லிட்டர் நீர்) பாதுகாப்புக்குப் பயன்படுத்தலாம்; லேபிளைப் பின்பற்றி மீண்டும் மீண்டும் அதிகமாகத் தெளிக்க வேண்டாம்.",
            "hi": "जीवाणु अंगमारी के लिए भरोसेमंद उपचारात्मक छिड़काव नहीं है। कृषि विशेषज्ञ पुष्टि करें और स्थानीय लेबल अनुमति दे तो कॉपर ऑक्सीक्लोराइड 50% WP (अक्सर लगभग 2.5 ग्राम/लीटर पानी) बचाव के लिए लें; लेबल मानें और बार-बार अधिक छिड़काव न करें।",
        },
        "prevention": {
            "en": "Choose resistant varieties where available, use clean seed, rotate crops, and destroy infected stalks after harvest.",
            "ta": "கிடைக்கும் இடங்களில் எதிர்ப்பு ரகத்தைத் தேர்ந்தெடுத்து, சுத்தமான விதை பயன்படுத்தி, பயிர் சுழற்சி செய்யுங்கள்; அறுவடைக்குப் பின் நோயுள்ள தண்டுகளை அழிக்கவும்.",
            "hi": "जहाँ उपलब्ध हो प्रतिरोधी किस्म चुनें, स्वच्छ बीज लें, फसल चक्र अपनाएँ और कटाई के बाद संक्रमित डंठल नष्ट करें।",
        },
    },
    {
        "id": "groundnut_tikka_leaf_spot",
        "crop": "Groundnut",
        "condition_type": "necrosis",
        "name": {
            "en": "Groundnut Tikka leaf spot",
            "ta": "நிலக்கடலை டிக்கா இலைப்புள்ளி",
            "hi": "मूँगफली का टिक्का पत्ती धब्बा",
        },
        "symptoms": {
            "en": "Brown circular spots with yellow edges appear on leaves; severe infection causes early leaf drop.",
            "ta": "மஞ்சள் விளிம்புடன் வட்டமான பழுப்பு புள்ளிகள் தோன்றும்; கடுமையாகப் பாதித்தால் இலைகள் முன்கூட்டியே உதிரும்.",
            "hi": "पत्तियों पर पीले किनारों वाले गोल भूरे धब्बे बनते हैं; गंभीर रोग में पत्तियाँ समय से पहले गिरती हैं।",
        },
        "organic_treatment": {
            "en": "Remove infected residue, rotate with a non-legume crop, and use a locally registered Trichoderma seed treatment at its label rate. Keep the canopy open and avoid late-day overhead watering.",
            "ta": "நோயுள்ள எச்சங்களை அகற்றி, பயறு அல்லாத பயிருடன் சுழற்சி செய்யுங்கள். பதிவு செய்யப்பட்ட டிரைக்கோடெர்மா விதை நேர்த்தியை லேபிள் அளவில் பயன்படுத்துங்கள். செடிகளுக்குள் காற்றோட்டம் வைத்து, மாலை நேர மேல்நீர் பாசனத்தைத் தவிர்க்கவும்.",
            "hi": "संक्रमित अवशेष हटाएँ और गैर-दलहनी फसल के साथ चक्र अपनाएँ। पंजीकृत ट्राइकोडर्मा बीज उपचार लेबल मात्रा पर करें। पौधों में हवा आने दें और देर शाम ऊपर से पानी न दें।",
        },
        "chemical_treatment": {
            "en": "For confirmed Tikka leaf spot, a locally registered mancozeb 75% WP protectant is commonly used around 2 g/L water where the label allows. Observe the label, protective equipment, and pre-harvest interval.",
            "ta": "டிக்கா இலைப்புள்ளி உறுதியானால், லேபிள் அனுமதிக்கும் இடங்களில் பதிவு செய்யப்பட்ட மான்கோசெப் 75% WP சுமார் 2 கிராம்/லிட்டர் நீரில் பாதுகாப்பு மருந்தாகப் பொதுவாகப் பயன்படுத்தப்படுகிறது. லேபிள், பாதுகாப்பு உடை மற்றும் அறுவடை இடைவெளியைப் பின்பற்றுங்கள்.",
            "hi": "टिक्का धब्बे की पुष्टि पर, लेबल अनुमति दे तो पंजीकृत मैनकोज़ेब 75% WP आम तौर पर लगभग 2 ग्राम/लीटर पानी पर सुरक्षात्मक रूप से लें। लेबल, सुरक्षा उपकरण और कटाई-पूर्व अंतराल मानें।",
        },
        "prevention": {
            "en": "Rotate crops, sow at locally recommended spacing, remove volunteer groundnut plants, and avoid continuous groundnut on the same field.",
            "ta": "பயிர் சுழற்சி செய்து, உள்ளூர் பரிந்துரையிலான இடைவெளியில் விதையுங்கள். தானாக முளைத்த நிலக்கடலைச் செடிகளை அகற்றி, ஒரே வயலில் தொடர்ந்து நிலக்கடலை பயிரிட வேண்டாம்.",
            "hi": "फसल चक्र अपनाएँ और स्थानीय रूप से सुझाई गई दूरी पर बुवाई करें। स्वयं उगे मूँगफली पौधे हटाएँ और एक ही खेत में लगातार मूँगफली न लगाएँ।",
        },
    },
    {
        "id": "general_nitrogen_chlorosis",
        "crop": "General",
        "condition_type": "chlorosis",
        "name": {
            "en": "Leaf yellowing / possible nutrient stress",
            "ta": "இலை மஞ்சளாதல் / ஊட்டச்சத்து குறைவு இருக்கலாம்",
            "hi": "पत्तियों का पीलापन / पोषक तत्व की कमी की आशंका",
        },
        "symptoms": {
            "en": "Leaves look pale or yellow. The pattern varies by nutrient and crop; waterlogging, drought, pests, and disease may look similar.",
            "ta": "இலைகள் வெளிர் அல்லது மஞ்சளாகத் தெரியும். பயிர் மற்றும் ஊட்டச்சத்தைப் பொறுத்து அறிகுறி மாறும்; நீர் தேக்கம், வறட்சி, பூச்சி அல்லது நோயும் இதேபோல் தோன்றலாம்.",
            "hi": "पत्तियाँ हल्की या पीली दिखती हैं। लक्षण फसल और पोषक तत्व के अनुसार बदलते हैं; जलभराव, सूखा, कीट या रोग भी ऐसे दिख सकते हैं।",
        },
        "organic_treatment": {
            "en": "Check soil moisture and drainage first. Add mature compost or green manure and remove weeds; seek a soil test before choosing a nutrient.",
            "ta": "முதலில் மண்ணின் ஈரத்தையும் வடிகாலையும் பாருங்கள். மக்கிய உரம் அல்லது பசுந்தாள் உரம் சேர்த்து களைகளை அகற்றுங்கள்; ஊட்டச்சத்தைத் தேர்வுசெய்ய மண் பரிசோதனை செய்யுங்கள்.",
            "hi": "पहले मिट्टी की नमी और जलनिकास जाँचें। सड़ी खाद या हरी खाद दें और खरपतवार हटाएँ; पोषक तत्व चुनने से पहले मिट्टी की जाँच कराएँ।",
        },
        "chemical_treatment": {
            "en": "Do not treat yellow leaves by guesswork. If nitrogen deficiency is confirmed, a 1% urea foliar solution (10 g/L water) is a common gentle starting concentration where local crop guidance permits. Test a few leaves first and follow the product label.",
            "ta": "ஊகித்து மஞ்சள் இலைகளுக்கு மருந்திட வேண்டாம். நைட்ரஜன் குறைவு உறுதியானால், உள்ளூர் பயிர் ஆலோசனை அனுமதிக்கும் இடத்தில் 1% யூரியா இலைத் தெளிப்பு (10 கிராம்/லிட்டர் நீர்) பொதுவான மிதமான அளவு. முதலில் சில இலைகளில் சோதித்து, தயாரிப்பு லேபிளைப் பின்பற்றுங்கள்.",
            "hi": "अनुमान से पीली पत्तियों पर दवा न दें। नाइट्रोजन की कमी की पुष्टि हो तो स्थानीय सलाह अनुमति दे वहाँ 1% यूरिया घोल (10 ग्राम/लीटर पानी) हल्की शुरुआती मात्रा है। पहले कुछ पत्तियों पर जाँचें और उत्पाद लेबल मानें।",
        },
        "prevention": {
            "en": "Use soil testing, balanced fertilizer, clean drainage, and regular scouting. Yellowing alone is not enough to identify a nutrient deficiency.",
            "ta": "மண் பரிசோதனை செய்து, சமநிலை உரம் பயன்படுத்தி, வடிகாலைச் சீராக வைத்து, பயிரை அடிக்கடி பாருங்கள். மஞ்சளாதல் மட்டும் ஊட்டச்சத்து குறைவை உறுதிப்படுத்தாது.",
            "hi": "मिट्टी की जाँच, संतुलित खाद, अच्छा जलनिकास और नियमित निरीक्षण अपनाएँ। केवल पीलापन देखकर पोषक तत्व की कमी तय न करें।",
        },
    },
    {
        "id": "general_leaf_blight",
        "crop": "General",
        "condition_type": "necrosis",
        "name": {
            "en": "Leaf spots or blight (cause not confirmed)",
            "ta": "இலைப்புள்ளி அல்லது கருகல் (காரணம் உறுதி செய்யப்படவில்லை)",
            "hi": "पत्ती धब्बा या झुलसा (कारण की पुष्टि नहीं)",
        },
        "symptoms": {
            "en": "Brown or dark patches are visible on the leaf. Fungi, bacteria, insects, sun injury, and nutrient stress can look alike in a photo.",
            "ta": "இலையில் பழுப்பு அல்லது கருமையான பகுதிகள் தெரிகின்றன. பூஞ்சை, பாக்டீரியா, பூச்சி, வெயில் சேதம், ஊட்டச்சத்து குறைவு ஆகியவை படத்தில் ஒரேபோல் தெரியலாம்.",
            "hi": "पत्ती पर भूरे या गहरे हिस्से दिखते हैं। फफूंद, जीवाणु, कीट, धूप की चोट और पोषक कमी तस्वीर में एक जैसे लग सकते हैं।",
        },
        "organic_treatment": {
            "en": "Remove only badly affected leaves, keep them out of the plot, clean tools between plants, and water at the soil rather than over leaves. Confirm the cause before applying a treatment.",
            "ta": "மிகவும் பாதிக்கப்பட்ட இலைகளை மட்டும் அகற்றி வயலுக்கு வெளியே வையுங்கள். செடிகளுக்கு இடையில் கருவிகளைச் சுத்தம் செய்து, இலைகளுக்கு மேலாக அல்லாமல் மண்ணில் நீர் விடுங்கள். மருந்திடுவதற்கு முன் காரணத்தை உறுதிப்படுத்துங்கள்.",
            "hi": "बहुत प्रभावित पत्तियाँ ही हटाकर खेत से बाहर रखें। पौधों के बीच औज़ार साफ़ करें और पत्तियों के बजाय मिट्टी में पानी दें। उपचार से पहले कारण की पुष्टि करें।",
        },
        "chemical_treatment": {
            "en": "Do not spray a fungicide until a fungal disease is confirmed. If a local agronomist confirms a susceptible fungal leaf spot, use only a crop-registered product at its current label rate; wear protective gear and observe the pre-harvest interval.",
            "ta": "பூஞ்சை நோய் உறுதியாகும் முன் பூஞ்சைக் கொல்லி தெளிக்க வேண்டாம். உள்ளூர் வேளாண் நிபுணர் பூஞ்சை இலைப்புள்ளி என உறுதிப்படுத்தினால், அந்தப் பயிருக்குப் பதிவு செய்யப்பட்ட மருந்தை தற்போதைய லேபிள் அளவில் மட்டும் பயன்படுத்துங்கள்; பாதுகாப்பு உடை அணிந்து அறுவடை இடைவெளியைப் பின்பற்றுங்கள்.",
            "hi": "फफूंद रोग की पुष्टि से पहले फफूंदनाशक न छिड़कें। स्थानीय कृषि विशेषज्ञ फफूंद धब्बे की पुष्टि करें तो उसी फसल के लिए पंजीकृत उत्पाद वर्तमान लेबल मात्रा पर ही लें; सुरक्षा उपकरण पहनें और कटाई-पूर्व अंतराल मानें।",
        },
        "prevention": {
            "en": "Scout both sides of leaves, improve airflow, avoid moving wet plant material between plots, and ask a local extension worker when symptoms spread.",
            "ta": "இலைகளின் இருபுறத்தையும் பாருங்கள்; காற்றோட்டம் ஏற்படுத்தி, ஈரமான தாவரப் பகுதிகளை வயல்களுக்கு இடையில் எடுத்துச் செல்ல வேண்டாம். அறிகுறி பரவினால் உள்ளூர் வேளாண் அலுவலரிடம் கேளுங்கள்.",
            "hi": "पत्तियों के दोनों ओर देखें, हवा का आवागमन बढ़ाएँ और गीली पौध सामग्री खेतों के बीच न ले जाएँ। लक्षण फैलें तो स्थानीय कृषि कार्यकर्ता से सलाह लें।",
        },
    },
    {
        "id": "general_healthy_maintenance",
        "crop": "General",
        "condition_type": "healthy",
        "name": {
            "en": "Healthy crop maintenance",
            "ta": "ஆரோக்கியமான பயிர் பராமரிப்பு",
            "hi": "स्वस्थ फसल की देखभाल",
        },
        "symptoms": {
            "en": "Leaves are mostly green with no clear expanding lesions. Keep checking because an early problem may not yet be visible.",
            "ta": "இலைகள் பெரும்பாலும் பச்சையாக உள்ளன; பரவும் புள்ளிகள் தெளிவாக இல்லை. ஆரம்ப பாதிப்பு உடனே தெரியாமல் இருக்கலாம் என்பதால் தொடர்ந்து கவனியுங்கள்.",
            "hi": "पत्तियाँ अधिकतर हरी हैं और फैलते घाव साफ़ नहीं दिखते। शुरुआती समस्या अभी दिखाई न दे, इसलिए निगरानी जारी रखें।",
        },
        "organic_treatment": {
            "en": "No treatment is needed now. Keep plants healthy with clean water, mulch, mature compost, and regular checks; protect flowering plants and pollinators.",
            "ta": "இப்போது மருந்து தேவையில்லை. சுத்தமான நீர், மூடாக்கு, மக்கிய உரம் மற்றும் வழக்கமான பரிசோதனையால் பயிரை ஆரோக்கியமாக வைத்திருங்கள்; பூக்கும் செடிகளையும் மகரந்தச் சேர்க்கையாளர்களையும் பாதுகாக்கவும்.",
            "hi": "अभी उपचार की ज़रूरत नहीं है। साफ़ पानी, मल्च, सड़ी खाद और नियमित जाँच से फसल स्वस्थ रखें; फूलों और परागण करने वाले जीवों की रक्षा करें।",
        },
        "chemical_treatment": {
            "en": "No pesticide or extra fertilizer is recommended for a healthy-looking crop. Apply nutrients only when a soil test or crop recommendation calls for them; follow local labels.",
            "ta": "ஆரோக்கியமாகத் தெரியும் பயிருக்கு பூச்சிக்கொல்லி அல்லது கூடுதல் உரம் தேவையில்லை. மண் பரிசோதனை அல்லது பயிர் பரிந்துரை கூறினால் மட்டுமே ஊட்டச்சத்து இடுங்கள்; உள்ளூர் லேபிளைப் பின்பற்றுங்கள்.",
            "hi": "स्वस्थ दिखती फसल में कीटनाशक या अतिरिक्त खाद की ज़रूरत नहीं है। मिट्टी-जाँच या फसल सलाह कहे तभी पोषक तत्व दें और स्थानीय लेबल मानें।",
        },
        "prevention": {
            "en": "Scout a few plants weekly, use crop rotation and clean seed, keep drainage clear, and record changes in weather or symptoms.",
            "ta": "வாரந்தோறும் சில செடிகளைப் பரிசோதித்து, பயிர் சுழற்சி மற்றும் சுத்தமான விதை பயன்படுத்துங்கள். வடிகாலைச் சீராக வைத்து, வானிலை அல்லது அறிகுறி மாற்றங்களைக் குறித்துக்கொள்ளுங்கள்.",
            "hi": "हर सप्ताह कुछ पौधे देखें, फसल चक्र और स्वच्छ बीज अपनाएँ, जलनिकास साफ़ रखें और मौसम या लक्षणों में बदलाव लिखें।",
        },
    },
    {
        "id": "potato_early_blight",
        "crop": "Potato",
        "condition_type": "necrosis",
        "name": {
            "en": "Potato early blight",
            "ta": "உருளைக்கிழங்கு ஆரம்ப இலைக் கருகல்",
            "hi": "आलू का अगेती झुलसा रोग",
        },
        "symptoms": {
            "en": "Older leaves develop brown spots, often with concentric rings; spots may merge and cause yellowing.",
            "ta": "பழைய இலைகளில் வட்ட வளையங்களுடன் பழுப்பு புள்ளிகள் தோன்றலாம்; புள்ளிகள் சேர்ந்து மஞ்சளாதல் ஏற்படலாம்.",
            "hi": "पुरानी पत्तियों पर अक्सर गोल छल्लों वाले भूरे धब्बे बनते हैं; धब्बे मिलकर पीलापन कर सकते हैं।",
        },
        "organic_treatment": {
            "en": "Remove badly affected leaves and crop residue, keep foliage dry, and use a registered Bacillus or Trichoderma product only at its label rate.",
            "ta": "மிகவும் பாதிக்கப்பட்ட இலைகள் மற்றும் பயிர் எச்சங்களை அகற்றி, இலைகளை உலர்ந்தபடி வைத்திருங்கள். பதிவு செய்யப்பட்ட பேசில்லஸ் அல்லது டிரைக்கோடெர்மா தயாரிப்பை லேபிள் அளவில் மட்டும் பயன்படுத்துங்கள்.",
            "hi": "बहुत प्रभावित पत्तियाँ और फसल-अवशेष हटाएँ तथा पत्तियों को सूखा रखें। पंजीकृत बैसिलस या ट्राइकोडर्मा उत्पाद केवल लेबल मात्रा पर लें।",
        },
        "chemical_treatment": {
            "en": "After confirming fungal early blight, a locally registered mancozeb 75% WP protectant is commonly used near 2 g/L where its label permits. Wear protective gear and follow the label and pre-harvest interval.",
            "ta": "பூஞ்சை ஆரம்பக் கருகல் உறுதியான பிறகே, லேபிள் அனுமதித்தால் பதிவு செய்யப்பட்ட மான்கோசெப் 75% WP பாதுகாப்பு மருந்தை சுமார் 2 கிராம்/லிட்டர் அளவில் பயன்படுத்துங்கள். பாதுகாப்பு உடை அணிந்து, லேபிள் மற்றும் அறுவடைக்கு முந்தைய இடைவெளியைப் பின்பற்றுங்கள்.",
            "hi": "फफूंद से होने वाले अगेती झुलसे की पुष्टि पर ही, लेबल अनुमति दे तो स्थानीय रूप से पंजीकृत मैनकोज़ेब 75% WP लगभग 2 ग्राम/लीटर पर लें। सुरक्षा उपकरण पहनें और लेबल व कटाई-पूर्व अंतराल मानें।",
        },
        "prevention": {
            "en": "Rotate with non-potato crops, use healthy seed tubers, maintain airflow, avoid wetting foliage, and remove infected residue after harvest.",
            "ta": "உருளைக்கிழங்கு அல்லாத பயிர்களுடன் சுழற்சி செய்து, ஆரோக்கியமான விதைக் கிழங்குகளைப் பயன்படுத்துங்கள். காற்றோட்டம் வைத்து, இலைகளை நனைக்காமல் நீர் விடுங்கள்; அறுவடைக்குப் பின் நோயுள்ள எச்சங்களை அகற்றுங்கள்.",
            "hi": "आलू के अलावा दूसरी फसल के साथ चक्र अपनाएँ और स्वस्थ बीज-कंद लें। हवा का आवागमन रखें, पत्तियाँ भिगोने से बचें और कटाई के बाद संक्रमित अवशेष हटाएँ।",
        },
    },
    {
        "id": "general_late_blight",
        "crop": "General",
        "condition_type": "necrosis",
        "name": {
            "en": "Late blight (tomato or potato)",
            "ta": "தாமத இலைக் கருகல் (தக்காளி அல்லது உருளைக்கிழங்கு)",
            "hi": "पछेती झुलसा (टमाटर या आलू)",
        },
        "symptoms": {
            "en": "Fast-spreading, water-soaked dark patches may appear on leaves and stems; humid weather can make the disease spread quickly. A photo alone cannot confirm it.",
            "ta": "இலை மற்றும் தண்டுகளில் நீர் ஊறியதுபோன்ற கரும்புள்ளிகள் வேகமாகப் பரவலாம்; ஈரமான வானிலையில் நோய் விரைவாகப் பரவும். படம் மட்டும் நோயை உறுதிப்படுத்தாது.",
            "hi": "पत्तियों और तनों पर पानी जैसे गहरे धब्बे तेजी से फैल सकते हैं; नम मौसम में रोग जल्दी बढ़ सकता है। केवल तस्वीर से पुष्टि नहीं होती।",
        },
        "organic_treatment": {
            "en": "Remove infected leaves and volunteer plants, keep them out of compost, and avoid handling plants when wet. Ask a local extension officer to confirm the disease before treatment.",
            "ta": "நோயுள்ள இலைகள் மற்றும் தானாக முளைத்த செடிகளை அகற்றி, உரக்குவியலில் போட வேண்டாம். ஈரமான செடிகளைத் தொடாதீர்கள்; சிகிச்சைக்கு முன் உள்ளூர் வேளாண் அலுவலரிடம் நோயை உறுதிப்படுத்துங்கள்.",
            "hi": "संक्रमित पत्तियाँ और अपने आप उगे पौधे हटाकर खाद से दूर रखें। गीले पौधों को न छुएँ और उपचार से पहले स्थानीय कृषि अधिकारी से रोग की पुष्टि कराएँ।",
        },
        "chemical_treatment": {
            "en": "Late blight needs prompt local diagnosis. If confirmed, use only an oomycete-active product registered for that crop in your state, at its current label rate; wear protective gear and observe the pre-harvest interval.",
            "ta": "தாமதக் கருகலுக்கு விரைவான உள்ளூர் நோயறிதல் தேவை. உறுதியானால், உங்கள் மாநிலத்தில் அந்தப் பயிருக்குப் பதிவு செய்யப்பட்ட ஓமைசீட் நோய்க்கான மருந்தை தற்போதைய லேபிள் அளவில் மட்டும் பயன்படுத்துங்கள்; பாதுகாப்பு உடை மற்றும் அறுவடை இடைவெளியைப் பின்பற்றுங்கள்.",
            "hi": "पछेती झुलसा में तुरंत स्थानीय निदान ज़रूरी है। पुष्टि होने पर अपने राज्य में उस फसल के लिए पंजीकृत ओओमाइसीट-रोधी उत्पाद केवल मौजूदा लेबल मात्रा पर लें; सुरक्षा उपकरण और कटाई-पूर्व अंतराल मानें।",
        },
        "prevention": {
            "en": "Use healthy seed or transplants, remove volunteer potato and tomato plants, improve airflow, avoid overhead irrigation, and scout frequently during cool, wet weather.",
            "ta": "ஆரோக்கியமான விதை அல்லது நாற்றுகளைப் பயன்படுத்தி, தானாக முளைத்த உருளைக்கிழங்கு மற்றும் தக்காளிச் செடிகளை அகற்றுங்கள். காற்றோட்டம் ஏற்படுத்தி, மேல்நீர் பாசனத்தைத் தவிர்த்து, குளிரும் ஈரமும் உள்ள காலத்தில் அடிக்கடி பரிசோதியுங்கள்.",
            "hi": "स्वस्थ बीज या पौधे लें, अपने आप उगे आलू और टमाटर हटाएँ, हवा का आवागमन बढ़ाएँ और ऊपर से पानी देने से बचें। ठंडे व नम मौसम में बार-बार निरीक्षण करें।",
        },
    },
    {
        "id": "tomato_leaf_mold",
        "crop": "Tomato",
        "condition_type": "necrosis",
        "name": {
            "en": "Tomato leaf mold",
            "ta": "தக்காளி இலைப் பூஞ்சை",
            "hi": "टमाटर का पत्ती फफूंद रोग",
        },
        "symptoms": {
            "en": "Pale yellow patches form on upper leaf surfaces, often with olive or gray velvety growth underneath in humid conditions.",
            "ta": "இலையின் மேற்புறத்தில் வெளிர் மஞ்சள் திட்டுகள் தோன்றலாம்; ஈரப்பதத்தில் கீழ்ப்புறம் ஆலிவ் அல்லது சாம்பல் நிற மென்மையான பூஞ்சை படலம் காணப்படும்.",
            "hi": "पत्ती की ऊपरी सतह पर हल्के पीले धब्बे बनते हैं; नमी में नीचे की ओर जैतूनी या धूसर मखमली फफूंद दिख सकती है।",
        },
        "organic_treatment": {
            "en": "Remove affected lower leaves, improve ventilation, reduce leaf wetness, and avoid overcrowding. Use a registered biological product only if local guidance recommends it.",
            "ta": "பாதிக்கப்பட்ட கீழ் இலைகளை அகற்றி, காற்றோட்டத்தை மேம்படுத்தி, இலைகள் ஈரமாக இருப்பதைக் குறைத்து, செடிகள் நெருக்கமாக வளர்வதைத் தவிர்க்குங்கள். உள்ளூர் ஆலோசனை கூறினால் மட்டுமே பதிவு செய்யப்பட்ட உயிரியல் தயாரிப்பைப் பயன்படுத்துங்கள்.",
            "hi": "प्रभावित निचली पत्तियाँ हटाएँ, हवा का आवागमन बढ़ाएँ, पत्तियों को गीला रहने से बचाएँ और पौधों को बहुत घना न रखें। स्थानीय सलाह हो तभी पंजीकृत जैविक उत्पाद लें।",
        },
        "chemical_treatment": {
            "en": "After local confirmation, a crop-registered protectant such as mancozeb 75% WP may be used at its current label rate (commonly near 2 g/L where permitted). Wear protective gear and observe the pre-harvest interval.",
            "ta": "உள்ளூரில் நோய் உறுதியான பிறகு, மான்கோசெப் 75% WP போன்ற பயிர்-பதிவு பாதுகாப்பு மருந்தை தற்போதைய லேபிள் அளவில் (அனுமதித்தால் பொதுவாக சுமார் 2 கிராம்/லிட்டர்) பயன்படுத்தலாம். பாதுகாப்பு உடை அணிந்து, அறுவடை இடைவெளியைப் பின்பற்றுங்கள்.",
            "hi": "स्थानीय पुष्टि के बाद, मैनकोज़ेब 75% WP जैसे फसल-पंजीकृत सुरक्षात्मक उत्पाद को मौजूदा लेबल मात्रा पर (जहाँ अनुमति हो, आम तौर पर लगभग 2 ग्राम/लीटर) लें। सुरक्षा उपकरण पहनें और कटाई-पूर्व अंतराल मानें।",
        },
        "prevention": {
            "en": "Use resistant varieties where available, space plants for airflow, ventilate protected structures, water at the soil, and remove infected leaves and crop debris.",
            "ta": "கிடைத்தால் எதிர்ப்பு ரகங்களைப் பயன்படுத்தி, காற்றோட்டத்திற்குச் செடிகளுக்கு இடைவெளி விடுங்கள். பாதுகாக்கப்பட்ட அமைப்புகளில் காற்றோட்டம் ஏற்படுத்தி, மண்ணில் நீர் விட்டு, நோயுள்ள இலைகள் மற்றும் எச்சங்களை அகற்றுங்கள்.",
            "hi": "उपलब्ध हो तो प्रतिरोधी किस्म लें और हवा के लिए पौधों में दूरी रखें। संरक्षित खेती में हवा आने दें, मिट्टी में पानी दें तथा संक्रमित पत्तियाँ और अवशेष हटाएँ।",
        },
    },
]


_CROP_ALIASES = {
    "rice": "Paddy",
    "paddy": "Paddy",
    "paddy (rice)": "Paddy",
    "paddy rice": "Paddy",
    "dhan": "Paddy",
    "tomato": "Tomato",
    "banana": "Banana",
    "plantain": "Banana",
    "cotton": "Cotton",
    "groundnut": "Groundnut",
    "peanut": "Groundnut",
    "corn": "Corn",
    "maize": "Corn",
    "pepper": "Pepper",
    "bell pepper": "Pepper",
    "general": "General",
}


def _normalise_crop(crop: str) -> str:
    return _CROP_ALIASES.get(crop.strip().casefold(), crop.strip().title())


def get_all_diseases(crop_filter: str = "All") -> List[DiseaseCard]:
    """Return a copy of all cards, optionally filtered by crop name."""
    if crop_filter.strip().casefold() == "all":
        return deepcopy(DISEASE_LIBRARY)
    crop_name = _normalise_crop(crop_filter)
    return deepcopy(
        [card for card in DISEASE_LIBRARY if card["crop"] == crop_name]
    )


def _metric(value: float) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return 0.0
    return number if math.isfinite(number) else 0.0


def _find_card(condition_type: str, crop_name: str, status: str) -> DiseaseCard:
    candidates = [
        card for card in DISEASE_LIBRARY if card["condition_type"] == condition_type
    ]
    status_text = status.casefold()

    if condition_type == "necrosis" and crop_name == "Tomato":
        if "bacterial" in status_text:
            preferred_id = "tomato_bacterial_leaf_spot"
        else:
            preferred_id = "tomato_early_blight"
        for card in candidates:
            if card["id"] == preferred_id:
                return card

    for card in candidates:
        if card["crop"] == crop_name:
            return card
    for card in candidates:
        if card["crop"] == "General":
            return card
    return DISEASE_LIBRARY[-1]


def _find_predicted_card(disease: str, crop_name: str) -> DiseaseCard | None:
    disease_text = re.sub(r"[^a-z0-9]+", " ", disease.casefold()).strip()
    if disease_text == "healthy" or disease_text.endswith(" healthy"):
        return _find_card("healthy", crop_name, "healthy")
    if any(
        term in disease_text
        for term in ("chewing pest", "caterpillar", "cabbage worm", "leaf hole")
    ):
        return next(
            card
            for card in DISEASE_LIBRARY
            if card["id"] == "general_chewing_pest_damage"
        )
    if "early blight" in disease_text:
        if crop_name == "Potato":
            return next(card for card in DISEASE_LIBRARY if card["id"] == "potato_early_blight")
        if crop_name == "Tomato":
            return next(card for card in DISEASE_LIBRARY if card["id"] == "tomato_early_blight")
    if "late blight" in disease_text:
        return next(card for card in DISEASE_LIBRARY if card["id"] == "general_late_blight")
    if "bacterial spot" in disease_text or "bacterial leaf spot" in disease_text:
        card_id = (
            "tomato_bacterial_leaf_spot"
            if crop_name == "Tomato"
            else "general_bacterial_leaf_spot"
        )
        return next(card for card in DISEASE_LIBRARY if card["id"] == card_id)
    if "leaf mold" in disease_text and crop_name == "Tomato":
        return next(card for card in DISEASE_LIBRARY if card["id"] == "tomato_leaf_mold")
    if "blast" in disease_text and crop_name == "Paddy":
        return next(card for card in DISEASE_LIBRARY if card["id"] == "paddy_leaf_blast")
    if "sigatoka" in disease_text and crop_name == "Banana":
        return next(card for card in DISEASE_LIBRARY if card["id"] == "banana_sigatoka")
    if "tikka" in disease_text and crop_name == "Groundnut":
        return next(card for card in DISEASE_LIBRARY if card["id"] == "groundnut_tikka_leaf_spot")
    if "bacterial blight" in disease_text and crop_name == "Cotton":
        return next(card for card in DISEASE_LIBRARY if card["id"] == "cotton_bacterial_blight")
    return None


def match_remedy(
    status: str,
    chlorosis_pct: float,
    necrosis_pct: float,
    crop: str = "General",
    detected_crop: str | None = None,
    detected_disease: str | None = None,
) -> DiseaseCard:
    """Map visual metrics and optional model labels to a localized remedy card."""
    chlorosis = max(0.0, _metric(chlorosis_pct))
    necrosis = max(0.0, _metric(necrosis_pct))
    status_text = status.casefold()
    crop_name = _normalise_crop(detected_crop or crop)
    predicted_card = _find_predicted_card(detected_disease or "", crop_name)
    if predicted_card is not None:
        return deepcopy(predicted_card)

    explicitly_healthy = any(
        indicator in status_text
        for indicator in ("healthy", "safe", "normal", "ஆரோக்கிய", "स्वस्थ")
    )
    status_indicates_necrosis = any(
        indicator in status_text
        for indicator in ("blight", "necrosis", "lesion", "கருகல்", "झुलसा")
    )
    status_indicates_stress = any(
        indicator in status_text
        for indicator in (
            "stress",
            "caution",
            "action",
            "yellow",
            "மஞ்சள்",
            "तनाव",
            "पीला",
        )
    )
    if chlorosis + necrosis < 5.0 and detected_disease:
        condition_type = "necrosis"
    elif chlorosis + necrosis < 5.0:
        if explicitly_healthy or not status_indicates_stress:
            condition_type = "healthy"
        elif status_indicates_necrosis:
            condition_type = "necrosis"
        else:
            condition_type = "chlorosis"
    elif necrosis >= max(chlorosis, 5.0):
        condition_type = "necrosis"
    elif chlorosis >= 5.0:
        condition_type = "chlorosis"
    elif status_indicates_necrosis:
        condition_type = "necrosis"
    else:
        condition_type = "chlorosis"

    card_crop = "General" if detected_disease else crop_name
    return deepcopy(_find_card(condition_type, card_crop, status_text))


if __name__ == "__main__":
    required_languages = {"en", "ta", "hi"}
    for disease in DISEASE_LIBRARY:
        for field in (
            "name",
            "symptoms",
            "organic_treatment",
            "chemical_treatment",
            "prevention",
        ):
            assert set(disease[field]) == required_languages, (
                f"{disease['id']} has incomplete {field} translations"
            )

    assert len(DISEASE_LIBRARY) >= 6
    assert len(get_all_diseases("Rice")) == 2
    for language in sorted(required_languages):
        card = match_remedy("Moderate Stress", 12.0, 28.0, crop="Tomato")
        print(f"{language}: {card['name'][language]}")
    healthy_card = match_remedy("Healthy", 0.0, 0.0, crop="General")
    chlorosis_card = match_remedy("Mild Stress", 30.0, 2.0, crop="Cotton")
    assert healthy_card["condition_type"] == "healthy"
    assert chlorosis_card["condition_type"] == "chlorosis"
    print("Disease translations, crop filtering, and remedy matching checks passed.")

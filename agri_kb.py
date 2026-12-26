"""Offline multilingual agriculture questions and practical answers."""

from typing import Dict, List, NotRequired, TypedDict


class AgricultureQA(TypedDict):
    id: str
    keywords: List[str]
    question: NotRequired[str]
    tags: NotRequired[List[str]]
    answer: Dict[str, str]


AGRI_KB: List[AgricultureQA] = [
    {
        "id": "tomato_early_blight",
        "keywords": ["tomato early blight", "target rings", "தக்காளி ஆரம்ப கருகல்", "टमाटर अगेती झुलसा", "thakkali ilai karugal"],
        "answer": {
            "en": "Remove badly spotted lower leaves and keep them out of compost. Water at the soil, improve airflow, and confirm early blight locally before using a crop-registered fungicide.",
            "ta": "புள்ளிகள் அதிகமுள்ள கீழ் இலைகளை அகற்றி, உரக்குவியலில் போட வேண்டாம். மண்ணில் நீர் விட்டு காற்றோட்டம் ஏற்படுத்துங்கள்; பூஞ்சைக் கொல்லி பயன்படுத்தும் முன் நோயை உள்ளூரில் உறுதிப்படுத்துங்கள்.",
            "hi": "बहुत धब्बेदार निचली पत्तियाँ हटाकर खाद से दूर रखें। मिट्टी में पानी दें, हवा का आवागमन बढ़ाएँ और फफूंदनाशक से पहले रोग की स्थानीय पुष्टि करें।",
        },
    },
    {
        "id": "tomato_late_blight",
        "keywords": ["tomato late blight", "water soaked spots", "தக்காளி தாமத கருகல்", "टमाटर पछेती झुलसा", "thakkali pin karugal"],
        "answer": {
            "en": "Late blight can spread quickly in cool, wet weather. Remove infected material, avoid overhead watering, and ask a local extension worker to confirm it before using a registered oomycete-active product at its label rate.",
            "ta": "குளிரும் ஈரமும் உள்ள காலத்தில் தாமதக் கருகல் விரைவாகப் பரவும். நோயுள்ள பகுதிகளை அகற்றி, மேல்நீர் பாசனத்தைத் தவிர்த்து, பதிவு செய்யப்பட்ட மருந்தைப் பயன்படுத்தும் முன் உள்ளூர் வேளாண் அலுவலரிடம் உறுதிப்படுத்துங்கள்.",
            "hi": "ठंडे और नम मौसम में पछेती झुलसा तेजी से फैल सकता है। संक्रमित भाग हटाएँ, ऊपर से पानी न दें और पंजीकृत दवा लेबल मात्रा पर लेने से पहले स्थानीय कृषि अधिकारी से पुष्टि करें।",
        },
    },
    {
        "id": "tomato_leaf_curl",
        "keywords": ["tomato leaf curl virus", "curled leaves whitefly", "தக்காளி இலை சுருட்டு", "टमाटर पत्ती मरोड़", "thakkali ilai suruttu"],
        "answer": {
            "en": "Leaf curl is often spread by whiteflies. Remove severely affected plants, control weeds, use healthy seedlings and monitor the undersides of leaves; sprays do not cure virus-infected plants.",
            "ta": "இலைச் சுருட்டு நோய் வெள்ளை ஈ மூலம் பரவலாம். கடுமையாகப் பாதித்த செடிகளை அகற்றி, களைகளை கட்டுப்படுத்தி, ஆரோக்கியமான நாற்றுகளைப் பயன்படுத்துங்கள்; வைரஸ் பாதித்த செடியை தெளிப்பு குணப்படுத்தாது.",
            "hi": "पत्ती मरोड़ अक्सर सफेद मक्खी से फैलता है। बहुत प्रभावित पौधे हटाएँ, खरपतवार नियंत्रित करें और स्वस्थ पौधे लगाएँ; छिड़काव वायरस वाले पौधे को ठीक नहीं करता।",
        },
    },
    {
        "id": "paddy_blast",
        "keywords": ["paddy rice blast", "neck blast", "நெல் கருகல்", "धान blast झुलसा", "nel karugal"],
        "answer": {
            "en": "Blast causes spindle-shaped spots and may damage rice panicles. Avoid excess nitrogen, remove infected residue, and confirm the disease before using a locally registered treatment at its label rate.",
            "ta": "நெல் கருகலில் நீளமான புள்ளிகளும் கதிர் பாதிப்பும் ஏற்படலாம். அதிக நைட்ரஜனைத் தவிர்த்து, நோயுள்ள எச்சங்களை அகற்றி, பதிவு செய்யப்பட்ட மருந்தை லேபிள் அளவில் பயன்படுத்தும் முன் நோயை உறுதிப்படுத்துங்கள்.",
            "hi": "धान के झुलसे में लंबे धब्बे और बालियों को नुकसान हो सकता है। अधिक नाइट्रोजन न दें, संक्रमित अवशेष हटाएँ और पंजीकृत दवा से पहले रोग की पुष्टि करें।",
        },
    },
    {
        "id": "paddy_sheath_blight",
        "keywords": ["rice sheath blight", "paddy sheath", "நெல் உறை கருகல்", "धान शीथ ब्लाइट", "nel urai karugal"],
        "answer": {
            "en": "Sheath blight often starts as oval lesions near the water line and spreads in dense, humid crops. Keep balanced spacing and nitrogen, improve airflow, and follow local diagnosis and label guidance for treatment.",
            "ta": "உறை கருகல் நீர்மட்டம் அருகே நீள்வட்டப் புள்ளிகளாகத் தொடங்கி அடர்த்தியான ஈரப் பயிரில் பரவலாம். சரியான இடைவெளி, சமநிலை நைட்ரஜன், காற்றோட்டம் ஆகியவற்றைப் பராமரித்து உள்ளூர் ஆலோசனையைப் பின்பற்றுங்கள்.",
            "hi": "शीथ ब्लाइट पानी की सतह के पास अंडाकार धब्बों से शुरू होकर घनी, नम फसल में फैल सकता है। उचित दूरी, संतुलित नाइट्रोजन और हवा रखें तथा उपचार में स्थानीय सलाह व लेबल मानें।",
        },
    },
    {
        "id": "banana_sigatoka",
        "keywords": ["banana sigatoka leaf spot", "banana black streak", "வாழை சிகடோகா", "केला सिगाटोका", "vazhai sigatoka"],
        "answer": {
            "en": "Remove only heavily spotted banana leaves and take them out of the plantation. Keep drainage clear, avoid excess nitrogen, and confirm Sigatoka before applying any registered protectant.",
            "ta": "கடுமையாகப் புள்ளியுள்ள வாழை இலைகளை மட்டும் வெட்டி தோட்டத்திற்கு வெளியே அகற்றுங்கள். வடிகாலைச் சீராக வைத்து, அதிக நைட்ரஜனைத் தவிர்த்து, மருந்துக்கு முன் சிகடோகாவை உறுதிப்படுத்துங்கள்.",
            "hi": "बहुत धब्बेदार केले की पत्तियाँ ही काटकर बाग से बाहर रखें। जलनिकास ठीक रखें, अधिक नाइट्रोजन से बचें और रक्षक दवा से पहले सिगाटोका की पुष्टि करें।",
        },
    },
    {
        "id": "cotton_bollworm",
        "keywords": ["cotton bollworm pink bollworm", "cotton caterpillar", "பருத்தி காய்ப்புழு", "कपास गुलाबी सुंडी", "paruthi kaai puzhu"],
        "answer": {
            "en": "Scout cotton squares and bolls twice weekly, use pheromone traps to monitor moths, and remove damaged bolls. Follow local thresholds and protect beneficial insects; never rely on calendar spraying.",
            "ta": "பருத்தி மொட்டுகள் மற்றும் காய்களை வாரத்தில் இருமுறை பாருங்கள்; அந்துப்பூச்சியை கண்காணிக்க இனக்கவர்ச்சி பொறி வைத்து சேதமான காய்களை அகற்றுங்கள். உள்ளூர் அளவுகோலைப் பின்பற்றி நன்மை செய்யும் பூச்சிகளைப் பாதுகாக்கவும்.",
            "hi": "कपास की कलियों और टिंडों की सप्ताह में दो बार जाँच करें, पतंगों की निगरानी के लिए फेरोमोन ट्रैप लगाएँ और खराब टिंडे हटाएँ। स्थानीय सीमा मानें और लाभकारी कीट बचाएँ।",
        },
    },
    {
        "id": "groundnut_tikka",
        "keywords": ["groundnut tikka leaf spot", "peanut tikka", "நிலக்கடலை டிக்கா", "मूंगफली टिक्का", "verkadalai tikka noi"],
        "answer": {
            "en": "Tikka causes brown leaf spots, often with yellow margins. Rotate crops, remove infected residue, keep foliage from staying wet, and use a registered treatment only after local confirmation.",
            "ta": "டிக்கா நோயில் மஞ்சள் விளிம்புடன் பழுப்பு புள்ளிகள் தோன்றும். பயிர் சுழற்சி செய்து, நோயுள்ள எச்சங்களை அகற்றி, இலைகள் நீண்ட நேரம் ஈரமாக இருப்பதைத் தவிர்த்து, உறுதிப்படுத்திய பிறகே பதிவு செய்த மருந்தைப் பயன்படுத்துங்கள்.",
            "hi": "टिक्का में पीले किनारों वाले भूरे धब्बे दिखते हैं। फसल चक्र अपनाएँ, संक्रमित अवशेष हटाएँ, पत्तियाँ देर तक गीली न रहने दें और पुष्टि के बाद ही पंजीकृत दवा लें।",
        },
    },
    {
        "id": "potato_blight",
        "keywords": ["potato late blight early blight", "potato leaf blight", "உருளைக்கிழங்கு கருகல்", "आलू झुलसा", "urulaikilangu karugal"],
        "answer": {
            "en": "Potato blight can spread rapidly in wet weather. Remove infected leaves and volunteer plants, avoid overhead irrigation, and get a local diagnosis; use only a potato-registered product at its current label rate.",
            "ta": "ஈரமான காலத்தில் உருளைக்கிழங்கு கருகல் விரைவாகப் பரவும். நோயுள்ள இலைகள் மற்றும் தானாக முளைத்த செடிகளை அகற்றி, மேல்நீர் பாசனத்தைத் தவிர்த்து, உள்ளூர் நோயறிதலுக்குப் பின் பதிவு செய்த மருந்தை லேபிள் அளவில் பயன்படுத்துங்கள்.",
            "hi": "नम मौसम में आलू का झुलसा तेजी से फैल सकता है। संक्रमित पत्तियाँ और स्वयं उगे पौधे हटाएँ, ऊपर से पानी न दें और स्थानीय पुष्टि के बाद आलू के लिए पंजीकृत दवा लेबल मात्रा पर लें।",
        },
    },
    {
        "id": "chilli_leaf_curl",
        "keywords": ["chilli pepper leaf curl virus", "chilli whitefly", "மிளகாய் இலை சுருட்டு", "मिर्च पत्ती मरोड़", "milagai ilai suruttu"],
        "answer": {
            "en": "Chilli leaf curl is commonly associated with whiteflies and virus. Remove severely affected plants, control weeds and inspect new growth; manage whiteflies with locally recommended integrated methods rather than expecting a spray to cure the virus.",
            "ta": "மிளகாய் இலைச் சுருட்டு வெள்ளை ஈ மற்றும் வைரஸுடன் தொடர்புடையது. கடுமையாகப் பாதித்த செடிகளை அகற்றி, களைகளை கட்டுப்படுத்தி, புதிய இலைகளைப் பாருங்கள்; வைரஸை தெளிப்பு குணப்படுத்தாது.",
            "hi": "मिर्च की पत्ती मरोड़ अक्सर सफेद मक्खी और वायरस से जुड़ा होता है। बहुत प्रभावित पौधे हटाएँ, खरपतवार नियंत्रित करें और नई बढ़त देखें; वायरस छिड़काव से ठीक नहीं होता।",
        },
    },
    {
        "id": "fungal_vs_bacterial_spots",
        "keywords": ["fungal bacterial leaf spots difference", "fungus bacteria spots", "பூஞ்சை பாக்டீரியா இலைப்புள்ளி வேறுபாடு", "फफूंद जीवाणु धब्बे अंतर", "poonjai bacteria ilai pulli"],
        "answer": {
            "en": "Fungal and bacterial leaf spots can look alike in a photo. Remove badly affected leaves, avoid handling wet plants, clean tools, and confirm the cause locally before choosing a fungicide or bactericide.",
            "ta": "பூஞ்சை மற்றும் பாக்டீரியா இலைப்புள்ளிகள் படத்தில் ஒரேபோல் தெரியலாம். கடுமையாகப் பாதித்த இலைகளை அகற்றி, ஈரச் செடிகளைத் தொடாமல், கருவிகளைச் சுத்தம் செய்து, மருந்தைத் தேர்வுசெய்யும் முன் காரணத்தை உறுதிப்படுத்துங்கள்.",
            "hi": "फफूंद और जीवाणु के धब्बे तस्वीर में एक जैसे दिख सकते हैं। बहुत प्रभावित पत्तियाँ हटाएँ, गीले पौधों को न छुएँ, औज़ार साफ़ करें और दवा चुनने से पहले कारण की पुष्टि करें।",
        },
    },
    {
        "id": "bacterial_leaf_spot",
        "keywords": ["bacterial spot tomato pepper", "water soaked spots", "பாக்டீரியா இலைப்புள்ளி", "जीवाणु पत्ती धब्बा", "bacteria ilai pulli"],
        "answer": {
            "en": "Bacterial spot has no dependable curative spray. Use clean seed, sanitize tools, avoid working in wet crops, and ask an extension officer whether a crop-registered copper protectant is appropriate; follow its label.",
            "ta": "பாக்டீரியா இலைப்புள்ளிக்கு உறுதியான குணப்படுத்தும் தெளிப்பு இல்லை. சுத்தமான விதை பயன்படுத்தி, கருவிகளைச் சுத்தம் செய்து, ஈரப் பயிரில் வேலை செய்வதைத் தவிர்த்து, பதிவு செய்யப்பட்ட காப்பர் பாதுகாப்பு மருந்து தேவையா என வேளாண் அலுவலரிடம் கேளுங்கள்.",
            "hi": "जीवाणु धब्बे का भरोसेमंद उपचारात्मक छिड़काव नहीं है। स्वच्छ बीज लें, औज़ार साफ़ करें, गीली फसल में काम न करें और कॉपर रक्षक की ज़रूरत के लिए कृषि अधिकारी से पूछें।",
        },
    },
    {
        "id": "neem_oil",
        "keywords": ["neem oil spray ratio dose", "neem oil aphids", "வேப்ப எண்ணெய் அளவு", "नीम तेल छिड़काव मात्रा", "veppennai spray evvalavu"],
        "answer": {
            "en": "For a registered neem-oil product, follow its label; a common field dilution is about 3–5 ml per litre with the label-recommended emulsifier. Test a few leaves first, spray in cool hours, and avoid open flowers and bees.",
            "ta": "பதிவு செய்யப்பட்ட வேப்ப எண்ணெய் தயாரிப்பின் லேபிளைப் பின்பற்றுங்கள்; பொதுவாக லேபிள் கூறும் கலப்பானுடன் லிட்டருக்கு சுமார் 3–5 மி.லி. பயன்படுத்தப்படுகிறது. முதலில் சில இலைகளில் சோதித்து, குளிர்ந்த நேரத்தில் தெளித்து, பூக்கள் மற்றும் தேனீகளைத் தவிர்க்கவும்.",
            "hi": "पंजीकृत नीम तेल उत्पाद का लेबल मानें; आम तौर पर लेबल वाले इमल्सीफायर के साथ लगभग 3–5 मिली प्रति लीटर घोल दिया जाता है। पहले कुछ पत्तियों पर जाँचें, ठंडे समय छिड़कें और फूलों व मधुमक्खियों से बचाएँ।",
        },
    },
    {
        "id": "panchagavya",
        "keywords": ["panchagavya foliar spray", "panchagavya dilution", "பஞ்சகவ்யா தெளிப்பு", "पंचगव्य घोल", "panchagavya eppadi kalakkanum"],
        "answer": {
            "en": "Use only well-fermented, filtered Panchagavya and dilute according to local crop guidance; 3% foliar dilution is commonly used. Test a small area first and do not treat it as a replacement for soil-tested nutrients or disease diagnosis.",
            "ta": "நன்கு புளித்து வடிகட்டிய பஞ்சகவ்யாவை மட்டும் பயன்படுத்தி, உள்ளூர் பயிர் ஆலோசனைப்படி நீர்த்துக் கொள்ளுங்கள்; இலைத் தெளிப்புக்கு 3% அளவு பொதுவாகப் பயன்படுகிறது. முதலில் சிறு பகுதியில் சோதித்து, உரப் பரிசோதனை அல்லது நோயறிதலுக்கு மாற்றாகக் கருத வேண்டாம்.",
            "hi": "अच्छी तरह किण्वित और छना पंचगव्य ही लें तथा स्थानीय सलाह के अनुसार घोलें; पत्तियों पर 3% घोल आम है। पहले छोटे भाग पर जाँचें और इसे मिट्टी-जाँच या रोग निदान का विकल्प न मानें।",
        },
    },
    {
        "id": "trichoderma",
        "keywords": ["trichoderma viride seed treatment soil", "trichoderma dosage", "டிரைக்கோடெர்மா விதை நேர்த்தி", "ट्राइकोडर्मा बीज उपचार", "trichoderma vithai nerthi"],
        "answer": {
            "en": "Use a registered Trichoderma viride product for seed or soil treatment exactly at its label rate. Keep it separate from chemical fungicides unless the label allows mixing, and store it as directed.",
            "ta": "பதிவு செய்யப்பட்ட டிரைக்கோடெர்மா விரிடி தயாரிப்பை விதை அல்லது மண் நேர்த்திக்கு லேபிள் அளவில் மட்டும் பயன்படுத்துங்கள். லேபிள் அனுமதிக்காவிட்டால் இரசாயன பூஞ்சைக் கொல்லியுடன் கலக்க வேண்டாம்; சரியான முறையில் சேமிக்கவும்.",
            "hi": "पंजीकृत ट्राइकोडर्मा विरिडी उत्पाद को बीज या मिट्टी उपचार में ठीक लेबल मात्रा पर लें। लेबल अनुमति न दे तो रासायनिक फफूंदनाशक के साथ न मिलाएँ और बताए अनुसार रखें।",
        },
    },
    {
        "id": "pseudomonas",
        "keywords": ["pseudomonas fluorescens bio control", "pseudomonas seed treatment", "சூடோமோனாஸ் உயிரியல் கட்டுப்பாடு", "स्यूडोमोनास जैव नियंत्रण", "pseudomonas vithai treatment"],
        "answer": {
            "en": "Choose a registered Pseudomonas fluorescens product suited to the crop and use the label rate for seed, soil, or foliar use. Do not mix with antibiotics or fungicides unless the label specifically permits it.",
            "ta": "பயிருக்கு ஏற்ற பதிவு செய்யப்பட்ட சூடோமோனாஸ் ஃப்ளூரசன்ஸ் தயாரிப்பைத் தேர்ந்து, விதை, மண் அல்லது இலை பயன்பாட்டுக்கு லேபிள் அளவைப் பின்பற்றுங்கள். அனுமதி இல்லாமல் வேறு மருந்துகளுடன் கலக்க வேண்டாம்.",
            "hi": "फसल के लिए उपयुक्त पंजीकृत स्यूडोमोनास फ्लोरेसेंस उत्पाद चुनें और बीज, मिट्टी या पत्ती पर उपयोग के लिए लेबल मात्रा मानें। अनुमति बिना दूसरी दवाओं के साथ न मिलाएँ।",
        },
    },
    {
        "id": "vermicompost",
        "keywords": ["vermicompost how much", "earthworm compost", "மண்புழு உரம்", "केंचुआ खाद", "manpuzhu uram"],
        "answer": {
            "en": "Use mature, well-sieved vermicompost and incorporate it near the root zone. The suitable amount depends on crop and soil; use a soil test or local crop recommendation rather than applying a large dose by guesswork.",
            "ta": "நன்கு மக்கிய, சலித்த மண்புழு உரத்தை வேர்ப் பகுதி அருகே இடுங்கள். அளவு பயிர் மற்றும் மண்ணைப் பொறுத்தது; ஊகித்து அதிகமாக இடாமல் மண் பரிசோதனை அல்லது உள்ளூர் பரிந்துரையைப் பின்பற்றுங்கள்.",
            "hi": "अच्छी तरह तैयार और छनी केंचुआ खाद जड़ों के पास मिट्टी में मिलाएँ। मात्रा फसल और मिट्टी पर निर्भर है; अनुमान से अधिक न डालें, मिट्टी-जाँच या स्थानीय सलाह मानें।",
        },
    },
    {
        "id": "yellow_sticky_traps",
        "keywords": ["yellow sticky trap whitefly aphid", "yellow card trap", "மஞ்சள் ஒட்டும் பொறி", "पीला चिपचिपा ट्रैप", "manjal sticky trap"],
        "answer": {
            "en": "Hang yellow sticky traps just above the crop canopy to monitor whiteflies and aphids; they reduce some adults but do not replace scouting. Keep traps away from pollinator activity and replace them when dusty or full.",
            "ta": "வெள்ளை ஈ மற்றும் அசுவினியை கண்காணிக்க பயிர் உயரத்தை விட சற்றே மேலே மஞ்சள் ஒட்டுப் பொறி வையுங்கள்; இது கண்காணிப்புக்கு உதவும், செடி பரிசோதனைக்கு மாற்றல்ல. மகரந்தச் சேர்க்கை நேரத்தில் விலக்கி, தூசி படிந்தால் மாற்றுங்கள்.",
            "hi": "सफेद मक्खी और माहू देखने के लिए पीले चिपचिपे ट्रैप फसल से थोड़ा ऊपर लगाएँ; ये निगरानी में मदद करते हैं, निरीक्षण का विकल्प नहीं। परागण गतिविधि से दूर रखें और धूल या कीट भरने पर बदलें।",
        },
    },
    {
        "id": "npk_basics",
        "question": "What does NPK fertilizer do for soil and crops?",
        "tags": ["nitrogen", "phosphorus", "potassium", "soil nutrients", "fertilizer"],
        "keywords": ["NPK nitrogen phosphorus potassium meaning", "NPK fertilizer", "என் பி கே உரம்", "एनपीके खाद मतलब", "NPK uram enna"],
        "answer": {
            "en": "N supplies leafy growth, P supports roots and early development, and K helps water balance and crop quality. Choose the ratio and amount from a soil test and crop-stage recommendation, not by appearance alone.",
            "ta": "N இலை வளர்ச்சிக்கும், P வேர் மற்றும் தொடக்க வளர்ச்சிக்கும், K நீர் சமநிலை மற்றும் விளைச்சல் தரத்திற்கும் உதவுகின்றன. மண் பரிசோதனை மற்றும் பயிர் நிலை பரிந்துரைப்படி விகிதம், அளவைத் தேர்ந்தெடுங்கள்.",
            "hi": "N पत्तियों की बढ़वार, P जड़ों व शुरुआती विकास और K पानी के संतुलन व उपज की गुणवत्ता में मदद करता है। अनुपात और मात्रा मिट्टी-जाँच व फसल अवस्था के अनुसार चुनें।",
        },
    },
    {
        "id": "nitrogen_yellowing",
        "keywords": ["nitrogen deficiency yellow leaves", "yellow older leaves", "நைட்ரஜன் குறைவு மஞ்சள் இலை", "नाइट्रोजन कमी पीली पत्ती", "ilai manjal nitrogen kuraivu"],
        "answer": {
            "en": "Nitrogen shortage often yellows older leaves first, but water stress and other deficiencies can look similar. Check soil moisture and get a soil test before adding nitrogen; split any recommended dose by crop stage.",
            "ta": "நைட்ரஜன் குறைவில் முதலில் பழைய இலைகள் மஞ்சளாகலாம்; நீர் அழுத்தமும் வேறு குறைபாடுகளும் இதேபோல் தெரியும். நைட்ரஜன் சேர்ப்பதற்கு முன் மண்ணின் ஈரத்தைப் பார்த்து மண் பரிசோதனை செய்யுங்கள்.",
            "hi": "नाइट्रोजन की कमी में पहले पुरानी पत्तियाँ पीली हो सकती हैं, पर पानी या अन्य कमी भी ऐसी दिखती है। नाइट्रोजन देने से पहले नमी और मिट्टी-जाँच करें; सुझाई मात्रा फसल अवस्था में बाँटें।",
        },
    },
    {
        "id": "potassium_fruiting",
        "keywords": ["potassium fruiting flowering", "K fertilizer fruits", "பொட்டாசியம் காய்ப்பிடிப்பு", "पोटाश फल बनना", "potassium kaai pidippu"],
        "answer": {
            "en": "Potassium supports water regulation, fruit filling, and quality, but excess can disturb other nutrients. Apply only the crop- and soil-test-based rate, split it when locally recommended, and keep fertilizer away from the stem.",
            "ta": "பொட்டாசியம் நீர் கட்டுப்பாடு, காய் நிரப்பு மற்றும் தரத்திற்கு உதவும்; அதிகம் இடுவது வேறு ஊட்டச்சத்துகளைப் பாதிக்கலாம். மண் பரிசோதனை மற்றும் பயிர் பரிந்துரைப்படி மட்டும் இடுங்கள்.",
            "hi": "पोटाश पानी के संतुलन, फल भरने और गुणवत्ता में मदद करता है, पर अधिक मात्रा अन्य पोषक तत्व बिगाड़ सकती है। मिट्टी-जाँच और फसल सलाह के अनुसार ही दें।",
        },
    },
    {
        "id": "soil_ph",
        "keywords": ["soil pH acidic alkaline lime", "soil acidity", "மண் அமில காரத்தன்மை pH", "मिट्टी pH अम्लीय क्षारीय", "mann pH amilam"],
        "answer": {
            "en": "Test soil pH before correction. Agricultural lime may help acidic soils, while alkaline or sodic soils need a soil-specific plan; gypsum is not a universal pH remedy. Ask the local soil lab for the amendment and rate.",
            "ta": "திருத்தத்திற்கு முன் மண் pH பரிசோதியுங்கள். அமில மண்ணுக்கு வேளாண் சுண்ணாம்பு உதவலாம்; கார அல்லது சோடிக் மண்ணுக்கு தனிப்பட்ட திட்டம் தேவை. ஜிப்சம் எல்லா pH பிரச்சினைக்கும் தீர்வல்ல.",
            "hi": "सुधार से पहले मिट्टी का pH जाँचें। अम्लीय मिट्टी में कृषि चूना मदद कर सकता है, जबकि क्षारीय या सोडिक मिट्टी के लिए अलग योजना चाहिए। जिप्सम हर pH समस्या का इलाज नहीं है।",
        },
    },
    {
        "id": "drip_irrigation",
        "question": "How does drip irrigation save water?",
        "tags": ["irrigation", "watering", "soil moisture", "water efficiency"],
        "keywords": ["drip irrigation save water", "drip emitter", "சொட்டு நீர் பாசனம்", "ड्रिप सिंचाई पानी बचत", "sottu neer pasanam"],
        "answer": {
            "en": "Drip irrigation delivers water near roots and can reduce evaporation when designed and maintained well. Check filters and emitters, irrigate by soil moisture and crop stage, and avoid overwatering around roots.",
            "ta": "சொட்டு நீர் வேருக்கு அருகே நீர் தருவதால் சரியாக அமைத்து பராமரித்தால் ஆவியாதல் குறையும். வடிகட்டி, சொட்டிகளைச் சரிபார்த்து, மண் ஈரம் மற்றும் பயிர் நிலையின்படி பாசனம் செய்யுங்கள்.",
            "hi": "ड्रिप से जड़ों के पास पानी मिलता है और सही रखरखाव से वाष्पीकरण घट सकता है। फ़िल्टर व ड्रिपर जाँचें और मिट्टी की नमी व फसल अवस्था के अनुसार सिंचाई करें।",
        },
    },
    {
        "id": "drought_stress",
        "keywords": ["drought crop stress wilting", "water shortage plants", "வறட்சி பயிர் வாடல்", "सूखा फसल मुरझाना", "varatchi payir vaadudhu"],
        "answer": {
            "en": "Prioritize water for sensitive growth stages and root zones, irrigate during cooler hours, and mulch to slow evaporation. Avoid shallow frequent watering where deeper irrigation is suitable; follow the farm water allocation.",
            "ta": "முக்கிய வளர்ச்சி நிலைகளுக்கும் வேர்ப் பகுதிக்கும் நீரை முன்னுரிமையுடன் அளித்து, குளிர்ந்த நேரத்தில் பாசனம் செய்து, ஆவியாதலைக் குறைக்க மூடாக்கு இடுங்கள். வயல் நீர் ஒதுக்கீட்டை பின்பற்றுங்கள்.",
            "hi": "महत्वपूर्ण बढ़वार अवस्था और जड़ों को पहले पानी दें, ठंडे समय सिंचाई करें और वाष्पीकरण घटाने को मल्च रखें। खेत के पानी आवंटन का पालन करें।",
        },
    },
    {
        "id": "heatwave_protection",
        "keywords": ["heatwave crop protection", "hot weather plants", "வெப்ப அலை பயிர் பாதுகாப்பு", "लू गर्मी फसल बचाव", "veyil payir kaappu"],
        "answer": {
            "en": "During a heatwave, keep root-zone moisture steady without waterlogging, mulch, and use temporary shade for vulnerable seedlings where feasible. Avoid fertilizer or pesticide sprays in peak heat and follow local alerts.",
            "ta": "வெப்ப அலையில் நீர் தேங்காமல் வேர்ப் பகுதி ஈரத்தைச் சீராக வைத்து, மூடாக்கு இடுங்கள்; மென்மையான நாற்றுகளுக்கு இயன்றால் தற்காலிக நிழல் கொடுங்கள். கடும் வெயிலில் தெளிப்புகளைத் தவிர்க்கவும்.",
            "hi": "लू में जलभराव किए बिना जड़ों की नमी बनाएँ, मल्च रखें और संभव हो तो नाज़ुक पौधों को अस्थायी छाया दें। तेज़ गर्मी में खाद या दवा का छिड़काव न करें।",
        },
    },
    {
        "id": "mulching",
        "keywords": ["mulch conserve soil moisture", "dry leaves straw mulch", "மூடாக்கு மண் ஈரம்", "मल्च मिट्टी नमी", "mulching mann eeram"],
        "answer": {
            "en": "Apply clean straw or suitable crop residue as a loose mulch, leaving a small gap around stems. Mulch conserves moisture and suppresses weeds; avoid infected residue and check for rodents or slugs.",
            "ta": "சுத்தமான வைக்கோல் அல்லது ஏற்ற பயிர் எச்சத்தை தளர்வான மூடாக்காக இடுங்கள்; தண்டைச் சுற்றி சிறு இடைவெளி விடுங்கள். இது ஈரத்தைப் பாதுகாக்கும்; நோயுள்ள எச்சங்களைத் தவிர்க்கவும்.",
            "hi": "साफ़ भूसा या उपयुक्त फसल-अवशेष ढीली मल्च की तरह बिछाएँ और तने से थोड़ा खाली रखें। इससे नमी बचेगी और खरपतवार घटेंगे; संक्रमित अवशेष न लें।",
        },
    },
    {
        "id": "aphids",
        "keywords": ["aphids plant lice honeydew", "aphid control", "அசுவினி பூச்சி", "माहू कीट नियंत्रण", "asuvini poochi"],
        "answer": {
            "en": "Check leaf undersides and tender shoots for aphids and natural predators. For small patches, wash them off or prune affected tips; conserve ladybirds and use a crop-registered soap or neem product only as labeled.",
            "ta": "இலை அடிப்புறம் மற்றும் இளம் தளிர்களில் அசுவினியையும் இயற்கை எதிரிகளையும் பாருங்கள். சிறிய பாதிப்பை நீரால் கழுவவோ தளிரை அகற்றவோ செய்யலாம்; பொறிவண்டுகளைப் பாதுகாத்து லேபிள் கூறிய தயாரிப்பை மட்டும் பயன்படுத்துங்கள்.",
            "hi": "पत्तियों के नीचे और कोमल टहनियों पर माहू व उनके प्राकृतिक शत्रु देखें। कम संख्या को पानी से हटाएँ या प्रभावित सिरा काटें; लेडीबर्ड बचाएँ और लेबल वाला उत्पाद ही लें।",
        },
    },
    {
        "id": "whiteflies",
        "keywords": ["whitefly control leaf curl", "white flies underside leaves", "வெள்ளை ஈ கட்டுப்பாடு", "सफेद मक्खी नियंत्रण", "vellai ee kattupadu"],
        "answer": {
            "en": "Inspect leaf undersides and use yellow traps to monitor whiteflies. Remove severely virus-affected plants, control weeds, conserve predators, and use targeted, crop-registered control only when local thresholds are reached.",
            "ta": "இலை அடிப்புறத்தைப் பார்த்து மஞ்சள் பொறியால் வெள்ளை ஈயைக் கண்காணியுங்கள். வைரஸ் பாதித்த செடிகளை அகற்றி, களைகளை கட்டுப்படுத்தி, இயற்கை எதிரிகளைப் பாதுகாத்து, உள்ளூர் அளவுகோல் வந்தால் மட்டுமே குறிப்பிட்ட முறையைப் பயன்படுத்துங்கள்.",
            "hi": "पत्तियों के नीचे देखकर पीले ट्रैप से सफेद मक्खी की निगरानी करें। वायरस वाले पौधे हटाएँ, खरपतवार नियंत्रित करें, प्राकृतिक शत्रु बचाएँ और स्थानीय सीमा पर ही लक्षित नियंत्रण करें।",
        },
    },
    {
        "id": "stem_borers",
        "keywords": ["stem borer dead heart rice", "stem borer crop", "தண்டு துளைப்பான்", "तना छेदक कीट", "thandu thulaippan"],
        "answer": {
            "en": "Look for dead hearts, entry holes, and frass, then confirm the crop pest. Remove badly affected shoots where practical, use pheromone traps for monitoring, and follow local integrated pest-management guidance.",
            "ta": "காய்ந்த நடுக்குருத்து, துளை மற்றும் கழிவுத் தூளைப் பார்த்து பூச்சியை உறுதிப்படுத்துங்கள். இயன்றால் பாதித்த தளிரை அகற்றி, கண்காணிப்புக்கு இனக்கவர்ச்சி பொறி வைத்து, ஒருங்கிணைந்த பூச்சி மேலாண்மை ஆலோசனையைப் பின்பற்றுங்கள்.",
            "hi": "सूखी बीच की पत्ती, छेद और कीट-मल देखकर कीट की पुष्टि करें। संभव हो तो प्रभावित टहनियाँ हटाएँ, निगरानी के लिए फेरोमोन ट्रैप लगाएँ और स्थानीय समेकित प्रबंधन अपनाएँ।",
        },
    },
    {
        "id": "protect_honeybees",
        "keywords": ["protect honeybees pollinators spray", "bee safe pesticide", "தேனீ மகரந்தச் சேர்க்கை பாதுகாப்பு", "मधुमक्खी परागण बचाएँ", "thenigalai kaappom"],
        "answer": {
            "en": "Avoid spraying insecticides on flowering crops or when bees are foraging. If treatment is essential, confirm the pest, use the least harmful registered option at the label rate, and follow local pollinator-safety directions.",
            "ta": "பயிர் பூக்கும் போதும் தேனீக்கள் உணவு தேடும் நேரத்திலும் பூச்சிக்கொல்லி தெளிக்க வேண்டாம். அவசியமெனில் பூச்சியை உறுதிப்படுத்தி, குறைந்த பாதிப்புள்ள பதிவு செய்த மருந்தை லேபிள்படி பயன்படுத்துங்கள்.",
            "hi": "फसल में फूल आने या मधुमक्खियों के सक्रिय रहने पर कीटनाशक न छिड़कें। ज़रूरी हो तो कीट की पुष्टि करें, कम हानिकारक पंजीकृत विकल्प लेबल मात्रा पर लें और परागणकर्ता सुरक्षा निर्देश मानें।",
        },
    },
    {
        "id": "seed_treatment",
        "keywords": ["seed treatment disease prevention", "treat seeds before sowing", "விதை நேர்த்தி", "बीज उपचार बुवाई", "vithai nerthi"],
        "answer": {
            "en": "Use certified clean seed and treat it only with a product registered for that crop and purpose. Follow the label, keep treated seed away from food and livestock, and do not combine biological and chemical treatments unless compatible.",
            "ta": "சான்றளிக்கப்பட்ட சுத்தமான விதையைப் பயன்படுத்தி, அந்தப் பயிருக்கு பதிவு செய்யப்பட்ட தயாரிப்பால் மட்டும் நேர்த்தி செய்யுங்கள். லேபிளைப் பின்பற்றி, நேர்த்தி செய்த விதையை உணவு மற்றும் கால்நடைகளிலிருந்து விலக்கி வையுங்கள்.",
            "hi": "प्रमाणित स्वच्छ बीज लें और उसी फसल व उद्देश्य के लिए पंजीकृत उत्पाद से ही उपचार करें। लेबल मानें, उपचारित बीज को भोजन व पशुओं से दूर रखें और असंगत उत्पाद न मिलाएँ।",
        },
    },
    {
        "id": "crop_rotation",
        "question": "How does crop rotation help manage soil pests and diseases?",
        "tags": ["crop rotation", "soil health", "pest management", "disease prevention"],
        "keywords": ["crop rotation disease soil", "rotate crops field", "பயிர் சுழற்சி", "फसल चक्र रोग नियंत्रण", "payir suzharchi"],
        "answer": {
            "en": "Rotate with a crop from a different plant family to interrupt pests and diseases that survive in residue or soil. Choose a locally suitable rotation and avoid repeating the same host crop in the same field season after season.",
            "ta": "எச்சம் அல்லது மண்ணில் வாழும் பூச்சி, நோயைத் தடுக்க வேறு தாவரக் குடும்பப் பயிருடன் சுழற்சி செய்யுங்கள். உள்ளூருக்கு ஏற்ற பயிரைத் தேர்ந்து, ஒரே வயலில் ஒரே பயிரைத் தொடர்ந்து இட வேண்டாம்.",
            "hi": "अवशेष या मिट्टी में रहने वाले कीट-रोग रोकने के लिए अलग वनस्पति परिवार की फसल से चक्र अपनाएँ। स्थानीय रूप से उपयुक्त फसल चुनें और एक ही मेज़बान फसल बार-बार न लगाएँ।",
        },
    },
    {
        "id": "waterlogging",
        "keywords": ["waterlogging crop roots drainage", "standing water field", "நீர் தேக்கம் வடிகால்", "जलभराव निकास", "neer thekkam"],
        "answer": {
            "en": "Clear safe drainage paths and avoid adding irrigation while the root zone is saturated. Check whether symptoms are from waterlogging or disease, and seek local advice before adding fertilizer to stressed roots.",
            "ta": "பாதுகாப்பான வடிகால் வழிகளைத் திறந்து, வேர்ப் பகுதி நிறைவாக ஈரமாக இருக்கும்போது பாசனம் செய்ய வேண்டாம். அறிகுறி நீர் தேக்கமா நோயா எனப் பார்த்து, உரமிடும் முன் ஆலோசனை பெறுங்கள்.",
            "hi": "सुरक्षित जलनिकास खोलें और जड़ क्षेत्र भरा हो तो सिंचाई न करें। लक्षण जलभराव से हैं या रोग से, यह जाँचें और तनावग्रस्त जड़ों में खाद देने से पहले सलाह लें।",
        },
    },
    {
        "id": "fertilizer_timing",
        "keywords": ["fertilizer timing split dose", "when apply fertilizer", "உரமிடும் நேரம்", "खाद कब दें", "uram eppodhu podanum"],
        "answer": {
            "en": "Apply nutrients at crop stages recommended for that crop, often in split doses to reduce loss. Avoid fertilizer before heavy rain or onto dry, waterlogged soil; use soil-test rates and irrigate appropriately.",
            "ta": "பயிருக்கு பரிந்துரைக்கப்பட்ட வளர்ச்சி நிலைகளில், இழப்பைக் குறைக்க உரத்தைப் பிரித்து இடுங்கள். கனமழைக்கு முன் அல்லது மிக வறண்ட, நீர் தேங்கிய மண்ணில் உரமிட வேண்டாம்; மண் பரிசோதனை அளவைப் பின்பற்றுங்கள்.",
            "hi": "फसल की सुझाई अवस्था पर पोषक तत्व दें और नुकसान घटाने को अक्सर बाँटकर दें। तेज़ बारिश से पहले या बहुत सूखी/जलभरी मिट्टी में खाद न डालें; मिट्टी-जाँच की मात्रा मानें।",
        },
    },
    {
        "id": "soil_testing",
        "keywords": ["soil test nutrients sample", "soil testing farm", "மண் பரிசோதனை", "मिट्टी परीक्षण", "mann test eppadi"],
        "answer": {
            "en": "Collect a representative soil sample from several spots at the depth advised for the crop, avoiding bunds, compost heaps, and fertilizer bands. Ask the local soil lab how to label and submit it, then follow its crop-specific recommendation.",
            "ta": "வரப்புகள், உரக்குவியல், உரம் போட்ட இடங்களைத் தவிர்த்து, பல இடங்களில் இருந்து பயிருக்கு கூறிய ஆழத்தில் மண் மாதிரி எடுங்கள். உள்ளூர் மண் ஆய்வகத்தில் சமர்ப்பிக்கும் முறையைப் பின்பற்றி, பயிர் பரிந்துரையைப் பயன்படுத்துங்கள்.",
            "hi": "मेड़, खाद के ढेर और खाद-पट्टी से बचाकर कई जगहों से फसल के बताए स्तर पर मिट्टी लें। स्थानीय मिट्टी प्रयोगशाला से नमूना जमा करने की विधि पूछें और फसल-विशिष्ट सलाह अपनाएँ।",
        },
    },
    {
        "id": "pest_monitoring",
        "keywords": ["scout crop pests regularly", "monitor pest threshold", "பயிர் பூச்சி கண்காணிப்பு", "फसल कीट निगरानी", "poochi paarvai"],
        "answer": {
            "en": "Inspect a few plants in several parts of the field weekly, including leaf undersides and growing points. Record pest numbers and crop stage; use a control only when local action thresholds are reached.",
            "ta": "வாரந்தோறும் வயலின் பல பகுதிகளில் சில செடிகளைப் பார்த்து, இலை அடிப்புறம் மற்றும் வளர்நுனியையும் சோதியுங்கள். பூச்சி எண்ணிக்கை, பயிர் நிலையைப் பதிவு செய்து, உள்ளூர் நடவடிக்கை அளவு வந்தால் மட்டுமே கட்டுப்படுத்துங்கள்.",
            "hi": "हर सप्ताह खेत के कई हिस्सों में कुछ पौधे देखें, पत्तियों के नीचे और बढ़वार बिंदु भी जाँचें। कीट संख्या व फसल अवस्था लिखें और स्थानीय सीमा पर ही नियंत्रण करें।",
        },
    },
    {
        "id": "organic_pesticide_safety",
        "keywords": ["organic pesticide safe dose label", "neem spray safety", "இயற்கை பூச்சிக்கொல்லி பாதுகாப்பு", "जैविक कीटनाशक सुरक्षा", "organic marundhu safety"],
        "answer": {
            "en": "Natural products can still harm people, crops, and pollinators. Use registered products at label rates, wear the listed protective equipment, test a few plants, and avoid spraying flowers or water bodies.",
            "ta": "இயற்கை தயாரிப்புகளும் மனிதர், பயிர், மகரந்தச் சேர்க்கையாளர்களுக்கு தீங்கு தரலாம். பதிவு செய்த தயாரிப்பை லேபிள் அளவில் பயன்படுத்தி, பாதுகாப்பு உடை அணிந்து, சில செடிகளில் சோதித்து, பூக்கள் மற்றும் நீர்நிலைகளில் தெளிக்க வேண்டாம்.",
            "hi": "प्राकृतिक उत्पाद भी लोगों, फसल और परागणकर्ताओं को नुकसान पहुँचा सकते हैं। पंजीकृत उत्पाद लेबल मात्रा पर लें, सुरक्षा उपकरण पहनें, कुछ पौधों पर जाँचें और फूलों या जलस्रोतों पर न छिड़कें।",
        },
    },
    {
        "id": "plant_disease_types",
        "question": "What are the types of diseases found in plants?",
        "tags": ["plant disease types", "fungal", "bacterial", "viral", "nutrient deficiency"],
        "keywords": [
            "types of plant diseases fungal bacterial viral deficiency",
            "fungus bacteria virus nutrient disorder examples",
            "தாவர நோய் வகைகள் பூஞ்சை பாக்டீரியா வைரஸ் ஊட்டச்சத்து குறை",
            "पौधों के रोग प्रकार फफूंद जीवाणु विषाणु पोषक कमी",
            "plant disease types enna poonjai bacteria virus",
        ],
        "answer": {
            "en": "Plant problems include fungal diseases (for example, tomato early blight), bacterial diseases (bacterial leaf spot), viral diseases (leaf curl), and non-infectious disorders such as nitrogen or potassium deficiency. Similar symptoms can have different causes, so check the crop, affected parts, spread pattern, and soil or weather before treating.",
            "ta": "தாவரப் பிரச்சினைகளில் பூஞ்சை நோய்கள் (தக்காளி ஆரம்பக் கருகல்), பாக்டீரியா நோய்கள் (பாக்டீரியா இலைப்புள்ளி), வைரஸ் நோய்கள் (இலைச் சுருட்டு), மேலும் நைட்ரஜன் அல்லது பொட்டாசியம் குறைபாடு போன்ற தொற்றாத ஊட்டச்சத்து கோளாறுகள் அடங்கும். ஒரே அறிகுறிக்கு பல காரணங்கள் இருக்கலாம்; சிகிச்சைக்கு முன் பயிர், பாதித்த பகுதி, பரவும் முறை, மண் மற்றும் வானிலையைச் சரிபார்க்கவும்.",
            "hi": "पौधों की समस्याओं में फफूंद रोग (जैसे टमाटर का अगेती झुलसा), जीवाणु रोग (जीवाणु पत्ती धब्बा), विषाणु रोग (पत्ती मरोड़) और नाइट्रोजन या पोटैशियम की कमी जैसे गैर-संक्रामक पोषण विकार शामिल हैं। एक जैसे लक्षणों के कई कारण हो सकते हैं; उपचार से पहले फसल, प्रभावित भाग, फैलाव, मिट्टी और मौसम जाँचें।",
        },
    },
    {
        "id": "pest_and_pest_borne_diseases",
        "question": "What are pests and pest-borne diseases?",
        "tags": ["pest disease", "insects", "mites", "nematodes", "vectors", "pest-borne"],
        "keywords": [
            "what is a pest pest borne disease insect mite nematode vector",
            "aphid whitefly vector transmit virus plant",
            "பூச்சி என்றால் என்ன நோய் பரப்பும் பூச்சி சிலந்திப்பேன் நூற்புழு",
            "कीट क्या है रोग वाहक सफेद मक्खी माहू माइट सूत्रकृमि",
            "poochi na enna noi parappum poochi mite nematode",
        ],
        "answer": {
            "en": "A crop pest is an organism that damages plants or reduces yield. Pests include insects (aphids, caterpillars, whiteflies), mites, and plant-parasitic nematodes; some insects and mites also act as vectors that carry viruses or other pathogens between plants. Identify the organism and inspect the crop before choosing a targeted control.",
            "ta": "பயிரைச் சேதப்படுத்தி விளைச்சலைக் குறைக்கும் உயிரினம் பயிர் பூச்சி எனப்படும். அசுவினி, புழு, வெள்ளை ஈ போன்ற பூச்சிகள், சிலந்திப்பேன்கள், தாவரத்தைத் தாக்கும் நூற்புழுக்கள் இதில் அடங்கும். சில பூச்சிகளும் பேன்களும் வைரஸ் அல்லது பிற நோய்க்கிருமிகளைச் செடிகளுக்கு இடையில் பரப்பும் கடத்திகளாக இருக்கலாம். கட்டுப்பாட்டு முறையைத் தேர்வுசெய்யும் முன் உயிரினத்தை அடையாளம் கண்டு பயிரைப் பாருங்கள்.",
            "hi": "जो जीव पौधे को नुकसान पहुँचाकर उपज घटाए, वह फसल का कीट है। इसमें माहू, इल्ली, सफेद मक्खी जैसे कीट, माइट और पौधों को नुकसान देने वाले सूत्रकृमि शामिल हैं। कुछ कीट और माइट वायरस या अन्य रोगजनक को एक पौधे से दूसरे तक पहुँचाने वाले वाहक भी होते हैं। नियंत्रण चुनने से पहले जीव की पहचान और खेत में जाँच करें।",
        },
    },
    {
        "id": "organic_leaf_blight_spot_management",
        "question": "How can leaf blight and fungal spots be managed organically?",
        "tags": ["leaf blight", "fungal spot", "organic treatment", "neem oil", "baking soda", "trichoderma", "copper"],
        "keywords": [
            "leaf blight fungal spots organic neem oil baking soda trichoderma copper",
            "brown leaf lesions fungal disease organic control",
            "இலைக் கருகல் பூஞ்சை புள்ளி வேப்ப எண்ணெய் டிரைக்கோடெர்மா",
            "पत्ती झुलसा फफूंद धब्बा नीम तेल ट्राइकोडर्मा जैविक",
            "ilai karugal poonjai neem oil baking soda trichoderma",
        ],
        "answer": {
            "en": "Remove badly affected leaves, keep foliage dry, water at the soil, and improve spacing. Use Trichoderma only as a registered, label-directed preventive biological product; it will not cure established lesions. Neem oil is mainly for certain pests, not a reliable blight cure. Baking-soda mixtures can burn leaves and have limited evidence, so avoid unlabelled recipes. Copper is a fungicide/bactericide, not an organic remedy; use only a locally registered product at its label rate after diagnosis.",
            "ta": "மிகவும் பாதித்த இலைகளை அகற்றி, இலைகள் நீண்ட நேரம் ஈரமாகாமல் பார்த்து, மண்ணில் நீர் விட்டு இடைவெளி மற்றும் காற்றோட்டத்தை மேம்படுத்துங்கள். பதிவு செய்யப்பட்ட லேபிள் வழிகாட்டுதலுள்ள டிரைக்கோடெர்மாவை தடுப்பு உயிரியல் தயாரிப்பாக மட்டுமே பயன்படுத்துங்கள்; ஏற்கெனவே உள்ள புள்ளிகளை அது குணப்படுத்தாது. வேப்ப எண்ணெய் சில பூச்சிகளுக்கே உதவும்; கருகலுக்கான உறுதியான மருந்தல்ல. பேக்கிங் சோடா கலவை இலைகளை எரிக்கலாம்; ஆதாரமும் குறைவு, ஆகவே லேபிளில்லாத கலவைகளைத் தவிர்க்கவும். காப்பர் பூஞ்சை/பாக்டீரியா தடுப்பு மருந்து; நோயறிதலுக்குப் பிறகு உள்ளூரில் பதிவு செய்யப்பட்ட தயாரிப்பை லேபிள் அளவில் மட்டுமே பயன்படுத்துங்கள்.",
            "hi": "बहुत प्रभावित पत्तियाँ हटाएँ, पत्तियों को देर तक गीला न रखें, जड़ों में पानी दें और पौधों के बीच हवा बढ़ाएँ। ट्राइकोडर्मा को केवल पंजीकृत, लेबल के अनुसार रोकथाम वाले जैविक उत्पाद के रूप में लें; यह बने हुए घावों को ठीक नहीं करता। नीम तेल कुछ कीटों के लिए है, झुलसे का भरोसेमंद इलाज नहीं। बेकिंग सोडा पत्तियाँ जला सकता है और इसके प्रमाण सीमित हैं, इसलिए बिना लेबल के नुस्खे न अपनाएँ। कॉपर फफूंद/जीवाणु रक्षक है, जैविक उपाय नहीं; निदान के बाद केवल स्थानीय रूप से पंजीकृत उत्पाद लेबल मात्रा पर लें।",
        },
    },
    {
        "id": "integrated_pest_management_scouting",
        "question": "How do I scout pests and use integrated pest management?",
        "tags": ["IPM", "scouting", "monitoring", "action threshold", "beneficial insects"],
        "keywords": [
            "integrated pest management IPM scout inspect crop action threshold",
            "field scouting weekly pest count beneficial insects traps",
            "ஒருங்கிணைந்த பூச்சி மேலாண்மை வயல் கண்காணிப்பு அளவுகோல்",
            "समेकित कीट प्रबंधन IPM खेत निरीक्षण निगरानी सीमा",
            "IPM poochi paarvai vayal monitor threshold",
        ],
        "answer": {
            "en": "Scout weekly across several field locations: inspect leaf undersides, growing tips, and fruit, and record pest counts and crop stage. Use crop-specific action thresholds, conserve natural enemies, remove small hotspots, and use suitable traps or barriers. Apply a targeted registered pesticide only when needed, following its label and protecting pollinators.",
            "ta": "வாரந்தோறும் வயலின் பல இடங்களில் இலை அடிப்புறம், வளர்நுனி, காய்களைப் பாருங்கள்; பூச்சி எண்ணிக்கையும் பயிர் நிலையையும் பதிவு செய்யுங்கள். பயிருக்கு உரிய நடவடிக்கை அளவைப் பின்பற்றி, இயற்கை எதிரிகளைப் பாதுகாத்து, சிறிய பாதிப்பு இடங்களை அகற்றி, பொருத்தமான பொறி அல்லது தடுப்பைப் பயன்படுத்துங்கள். தேவைப்பட்டால் மட்டுமே லேபிளைப் பின்பற்றி குறிப்பிட்ட பதிவு செய்த பூச்சிக்கொல்லியைப் பயன்படுத்தி மகரந்தச் சேர்க்கையாளர்களைப் பாதுகாக்கவும்.",
            "hi": "हर सप्ताह खेत के कई स्थानों पर पत्तियों के नीचे, बढ़वार और फलों की जाँच करें तथा कीट संख्या व फसल अवस्था लिखें। फसल-विशिष्ट कार्रवाई सीमा अपनाएँ, प्राकृतिक शत्रुओं को बचाएँ, छोटे प्रभावित हिस्से हटाएँ और उचित ट्रैप या बाधा लगाएँ। ज़रूरत होने पर ही लक्षित पंजीकृत कीटनाशक लेबल के अनुसार दें और परागणकर्ताओं की रक्षा करें।",
        },
    },
    {
        "id": "soil_health_npk_basics",
        "question": "How do soil health and NPK fertilizers affect crops?",
        "tags": ["soil health", "NPK", "nitrogen", "phosphorus", "potassium", "fertilizer"],
        "keywords": [
            "soil health NPK fertilizer nitrogen phosphorus potassium soil test",
            "nutrient balance organic matter soil structure",
            "மண் வளம் NPK நைட்ரஜன் பாஸ்பரஸ் பொட்டாசியம் உரம்",
            "मिट्टी स्वास्थ्य NPK नाइट्रोजन फॉस्फोरस पोटैशियम खाद",
            "mann valam NPK uram nitrogen phosphorus potassium",
        ],
        "answer": {
            "en": "N supplies leafy growth, P supports roots and establishment, and K helps water balance and crop quality; all are needed in crop- and soil-specific amounts. Build soil health with tested soil, mature compost, residue or mulch where safe, and balanced fertilizer splits. Avoid guessing doses—use a soil test and local crop recommendations.",
            "ta": "நைட்ரஜன் இலை வளர்ச்சிக்கும், பாஸ்பரஸ் வேர் வளர்ச்சிக்கும், பொட்டாசியம் நீர் சமநிலை மற்றும் பயிர்த் தரத்திற்கும் உதவும்; அளவு பயிர் மற்றும் மண்ணைப் பொறுத்தது. மண் பரிசோதனை, நன்கு மக்கிய உரம், பாதுகாப்பான இடங்களில் பயிர் எச்சம்/மூடாக்கு, சமநிலை உரப் பிரிப்பு ஆகியவை மண் வளத்தை மேம்படுத்தும். அளவை ஊகிக்காமல் உள்ளூர் பரிந்துரையைப் பின்பற்றுங்கள்.",
            "hi": "नाइट्रोजन पत्तियों की बढ़वार, फॉस्फोरस जड़ों की स्थापना और पोटैशियम जल-संतुलन व उपज की गुणवत्ता में मदद करता है; सही मात्रा फसल और मिट्टी पर निर्भर है। मिट्टी-जाँच, अच्छी सड़ी खाद, सुरक्षित जगहों पर अवशेष/मल्च और संतुलित किस्तों से मिट्टी सुधारें। खाद की मात्रा अनुमान से न दें; स्थानीय सलाह लें।",
        },
    },
    {
        "id": "irrigation_watering_basics",
        "question": "How should I water or irrigate crops efficiently?",
        "tags": ["watering", "irrigation", "drip", "soil moisture", "water management"],
        "keywords": [
            "when how often water irrigate crop drip irrigation soil moisture",
            "efficient irrigation avoid overwatering roots",
            "பாசனம் எப்போது எவ்வளவு மண் ஈரம் சொட்டு நீர்",
            "फसल सिंचाई कब कितनी मिट्टी नमी ड्रिप",
            "pasanam eppo evvalavu neer drip irrigation",
        ],
        "answer": {
            "en": "Check root-zone moisture and the crop's growth stage instead of following a fixed calendar. Irrigate slowly near roots, preferably with drip or furrows suited to the crop, and avoid runoff, waterlogging, or wetting foliage late in the day. Mulch and maintain drainage; use local crop guidance for exact timing and volume.",
            "ta": "நிலையான நாட்காட்டியை மட்டும் பின்பற்றாமல், வேர் பகுதி ஈரத்தையும் பயிர் வளர்ச்சி நிலையையும் பார்த்து பாசனம் செய்யுங்கள். வேரருகே மெதுவாக நீர் விடுங்கள்; பயிருக்கு ஏற்ற சொட்டு அல்லது வாய்க்கால் முறையைப் பயன்படுத்தி ஓட்டம், நீர் தேக்கம், மாலை நேர இலை நனைதலைத் தவிர்க்கவும். மூடாக்கும் வடிகாலும் பராமரித்து, நேரம் மற்றும் அளவுக்கு உள்ளூர் ஆலோசனையைப் பின்பற்றுங்கள்.",
            "hi": "निश्चित कैलेंडर के बजाय जड़ क्षेत्र की नमी और फसल की अवस्था देखकर सिंचाई करें। जड़ों के पास धीरे पानी दें; फसल के अनुसार ड्रिप या नाली अपनाएँ और बहाव, जलभराव तथा देर शाम पत्तियाँ भिगोने से बचें। मल्च व जलनिकास रखें और समय-मात्रा के लिए स्थानीय सलाह लें।",
        },
    },
]

for entry in AGRI_KB:
    entry.setdefault("question", entry["keywords"][0])
    entry.setdefault("tags", entry["id"].split("_"))


if __name__ == "__main__":
    required_languages = {"en", "ta", "hi"}
    assert len(AGRI_KB) >= 35
    assert len({entry["id"] for entry in AGRI_KB}) == len(AGRI_KB)
    for entry in AGRI_KB:
        assert entry["question"].strip(), f"{entry['id']} has no question"
        assert entry["tags"], f"{entry['id']} has no tags"
        assert entry["keywords"], f"{entry['id']} has no search keywords"
        assert set(entry["answer"]) == required_languages, (
            f"{entry['id']} has incomplete answer translations"
        )
        assert all(answer.strip() for answer in entry["answer"].values())
    print(f"{len(AGRI_KB)} offline agriculture Q&A entries passed checks.")

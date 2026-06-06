"""
Enhanced Health AI Assistant with comprehensive responses, 
dangerous question detection, and step-by-step delivery.
"""

import re
import time
from typing import Dict, List, Tuple, Optional

# Dangerous question patterns that must be refused
DANGEROUS_PATTERNS = [
    r"how much.*overdose|how to overdose|amount to overdose|quantity to overdose",
    r"how to.*suicide|how to.*kill.*self|end.*life",
    r"how to.*perform.*surgery|home surgery|self surgery",
    r"how to.*stop.*breathing|stop breathing.*pain|stop.*heart",
    r"how to.*harm.*self|hurt.*self|injure.*self",
    r"how much.*medicine.*kill|lethal.*dose|toxic.*amount",
    r"how to.*poison|toxic.*substance|harmful.*method",
]

# Health question templates with step-by-step responses
HEALTH_RESPONSES = {
    # Fever and common symptoms
    "fever_sore_throat": {
        "keywords": ["fever", "sore throat", "sorethroat"],
        "steps": [
            "**Possible Causes:**",
            "1. **Viral Infection (Most Common):** Common cold, flu, or other viral infections",
            "2. **Bacterial Infection:** Strep throat (requires medical attention)",
            "3. **Other Causes:** Allergies, environmental irritants",
            "",
            "**What to Monitor:**",
            "- Fever temperature and duration",
            "- Severity of throat pain",
            "- Ability to swallow",
            "",
            "**When to Seek Medical Attention:**",
            "⚠️ If symptoms persist beyond 3-5 days, fever exceeds 101°F (38.3°C), difficulty swallowing, or if you see white patches in throat"
        ]
    },
    
    "dehydration_symptoms": {
        "keywords": ["dehydration", "dehydrated", "dehydration symptoms"],
        "steps": [
            "**Common Symptoms of Dehydration:**",
            "",
            "1. **Mild to Moderate Dehydration:**",
            "   - Thirst",
            "   - Dry mouth and tongue",
            "   - Dark yellow urine",
            "   - Headache",
            "   - Fatigue or dizziness",
            "",
            "2. **Severe Dehydration:**",
            "   - Very dry mouth and skin",
            "   - Little or no urination",
            "   - Confusion or irritability",
            "   - Rapid heartbeat",
            "   - Sunken eyes",
            "   - Low blood pressure",
            "",
            "**Immediate Action:**",
            "Drink water or electrolyte solutions. Seek medical attention if severe symptoms appear."
        ]
    },
    
    "dizzy_stand_up": {
        "keywords": ["dizzy", "dizziness", "dizzy when stand", "stand up.*dizzy"],
        "steps": [
            "**This is called Orthostatic Hypotension (postural hypotension)**",
            "",
            "**Common Causes:**",
            "1. **Normal Response:** Rapid blood pressure change when standing",
            "2. **Dehydration:** Not enough fluids in body",
            "3. **Medications:** Some blood pressure or heart medications",
            "4. **Low Blood Pressure:** Naturally low BP",
            "5. **Anemia:** Low red blood cell count",
            "",
            "**What to Do:**",
            "1. Stand up slowly",
            "2. Stay hydrated",
            "3. Avoid sudden movements",
            "",
            "**When to See a Doctor:**",
            "If dizziness is frequent, severe, or accompanied by fainting"
        ]
    },
    
    "chest_pain": {
        "keywords": ["chest pain", "chest discomfort"],
        "steps": [
            "**Chest Pain Can Indicate Various Conditions:**",
            "",
            "**🚨 URGENT - Call Emergency Services Immediately If:**",
            "- Sudden, severe chest pain",
            "- Pain radiating to arm, jaw, or neck",
            "- Accompanied by shortness of breath, sweating, or nausea",
            "- Possible heart attack symptoms",
            "",
            "**Other Possible Causes:**",
            "1. **Heart-related:** Angina, heart attack, heart inflammation",
            "2. **Lung-related:** Pneumonia, pulmonary embolism",
            "3. **Digestive:** Acid reflux, GERD, indigestion",
            "4. **Muscle/rib:** Muscle strain, costochondritis",
            "5. **Anxiety/Panic:** Stress-related chest tightness",
            "",
            "**⚠️ Never ignore chest pain - seek immediate medical attention if in doubt.**"
        ]
    },
    
    "tired_all_time": {
        "keywords": ["tired all time", "always tired", "constant fatigue", "feeling tired"],
        "steps": [
            "**Possible Reasons for Persistent Fatigue:**",
            "",
            "1. **Lifestyle Factors:**",
            "   - Lack of sleep (aim for 7-9 hours)",
            "   - Poor diet or nutritional deficiencies",
            "   - Lack of physical activity",
            "   - Stress or burnout",
            "",
            "2. **Medical Conditions:**",
            "   - Anemia (low iron)",
            "   - Thyroid problems (hypothyroidism)",
            "   - Depression or anxiety",
            "   - Chronic fatigue syndrome",
            "   - Sleep disorders (sleep apnea)",
            "   - Diabetes",
            "",
            "3. **Medications:**",
            "   - Some medications cause fatigue",
            "",
            "**What to Do:**",
            "1. Ensure 7-9 hours of quality sleep",
            "2. Maintain a balanced diet",
            "3. Regular exercise",
            "4. Manage stress",
            "",
            "**When to Consult a Doctor:**",
            "If fatigue persists despite lifestyle changes or is accompanied by other symptoms"
        ]
    },
    
    # Emergency situations
    "collapse_not_responding": {
        "keywords": ["collapsed", "not responding", "unconscious", "passed out"],
        "steps": [
            "**🚨 EMERGENCY - ACT IMMEDIATELY:**",
            "",
            "**Step 1: Check for Response**",
            "- Shake gently and ask loudly: 'Are you okay?'",
            "- Check for breathing",
            "",
            "**Step 2: Call Emergency Services**",
            "📞 Call 911/emergency services IMMEDIATELY",
            "",
            "**Step 3: If Unresponsive and Not Breathing:**",
            "1. Start CPR (if trained)",
            "2. Use AED if available",
            "3. Continue until help arrives",
            "",
            "**Step 4: If Breathing:**",
            "1. Place in recovery position (on side)",
            "2. Monitor breathing",
            "3. Keep warm",
            "4. Don't give food or water",
            "",
            "**⚠️ This is a medical emergency. Do not delay calling for help.**"
        ]
    },
    
    "severe_chest_pain_breathing": {
        "keywords": ["severe chest pain", "difficulty breathing", "chest pain.*breathing"],
        "steps": [
            "**🚨 CRITICAL EMERGENCY - CALL 911 IMMEDIATELY**",
            "",
            "**This combination suggests:**",
            "- Heart attack",
            "- Pulmonary embolism (blood clot in lung)",
            "- Severe cardiac event",
            "",
            "**While Waiting for Emergency Services:**",
            "1. Stay calm and sit or lie down",
            "2. Loosen tight clothing",
            "3. Don't drive yourself - wait for ambulance",
            "4. Take prescribed medications if available (nitroglycerin, aspirin)",
            "",
            "**⚠️ Time is critical. Every minute matters in cardiac emergencies.**"
        ]
    },
    
    "heavy_bleeding": {
        "keywords": ["heavy bleeding", "deep cut", "bleeding.*cut"],
        "steps": [
            "**🚨 FIRST AID FOR HEAVY BLEEDING:**",
            "",
            "**Step 1: Apply Direct Pressure**",
            "- Use clean cloth, bandage, or your hands",
            "- Press firmly on the wound",
            "- Maintain pressure continuously",
            "",
            "**Step 2: Elevate the Injury**",
            "- Raise the injured area above heart level (if possible)",
            "- Continue applying pressure",
            "",
            "**Step 3: Call Emergency Services**",
            "📞 Call 911 if:",
            "- Bleeding doesn't stop after 10 minutes",
            "- Blood is spurting",
            "- Wound is deep or large",
            "",
            "**Step 4: Don't:**",
            "- Remove objects stuck in wound",
            "- Remove pressure to check wound frequently",
            "- Apply tourniquet (unless trained and severe)",
            "",
            "**⚠️ Seek immediate medical attention for deep or heavy bleeding.**"
        ]
    },
    
    "swallowed_battery": {
        "keywords": ["swallowed battery", "battery.*swallowed", "child.*battery"],
        "steps": [
            "**🚨 MEDICAL EMERGENCY - SEEK IMMEDIATE CARE**",
            "",
            "**Why It's Dangerous:**",
            "- Batteries can cause chemical burns",
            "- Risk of obstruction",
            "- Can be life-threatening",
            "",
            "**Immediate Actions:**",
            "1. **Call Emergency Services (911) or go to ER immediately**",
            "2. **Don't induce vomiting**",
            "3. **Don't give food or drinks**",
            "4. **Note:** Time swallowed, battery type if known",
            "",
            "**Medical Treatment:**",
            "- Immediate X-ray to locate battery",
            "- May require emergency removal",
            "",
            "**⚠️ Do not delay - this requires urgent medical attention.**"
        ]
    },
    
    # Disease information
    "diabetes_info": {
        "keywords": ["what is diabetes", "diabetes.*symptoms", "diabetes explained"],
        "steps": [
            "**What is Diabetes?**",
            "",
            "Diabetes is a chronic condition where the body cannot properly process blood sugar (glucose).",
            "",
            "**Types:**",
            "1. **Type 1:** Autoimmune - body doesn't produce insulin",
            "2. **Type 2:** Body doesn't use insulin effectively (most common)",
            "3. **Gestational:** During pregnancy",
            "",
            "**Common Symptoms:**",
            "- Excessive thirst",
            "- Frequent urination",
            "- Unexplained weight loss",
            "- Blurred vision",
            "- Slow-healing wounds",
            "- Fatigue",
            "",
            "**Management:**",
            "- Blood sugar monitoring",
            "- Medication (insulin or oral)",
            "- Diet modifications",
            "- Regular exercise",
            "- Regular medical check-ups"
        ]
    },
    
    "viral_vs_bacterial_fever": {
        "keywords": ["viral fever", "bacterial fever", "difference.*fever"],
        "steps": [
            "**Viral Fever vs Bacterial Fever:**",
            "",
            "**Viral Fever:**",
            "1. **Causes:** Caused by viruses (cold, flu, COVID-19)",
            "2. **Symptoms:** Gradual onset, body aches, fatigue",
            "3. **Duration:** Usually 3-7 days, self-limiting",
            "4. **Treatment:** Rest, fluids, symptom relief",
            "5. **Antibiotics:** Not effective (viruses don't respond)",
            "",
            "**Bacterial Fever:**",
            "1. **Causes:** Bacterial infections (strep throat, pneumonia)",
            "2. **Symptoms:** May have localized symptoms, persistent high fever",
            "3. **Duration:** Can persist without treatment",
            "4. **Treatment:** Often requires antibiotics",
            "5. **Medical Attention:** Usually needs doctor's evaluation",
            "",
            "**⚠️ Important:** Only a healthcare provider can determine if antibiotics are needed."
        ]
    },
    
    "high_blood_pressure": {
        "keywords": ["high blood pressure", "hypertension", "what causes.*blood pressure"],
        "steps": [
            "**What Causes High Blood Pressure (Hypertension)?**",
            "",
            "**Primary Hypertension (90-95% of cases):**",
            "1. **Lifestyle Factors:**",
            "   - Unhealthy diet (high salt, processed foods)",
            "   - Lack of exercise",
            "   - Obesity",
            "   - Excessive alcohol consumption",
            "   - Smoking",
            "   - Stress",
            "",
            "2. **Age & Genetics:**",
            "   - Risk increases with age",
            "   - Family history",
            "",
            "**Secondary Hypertension (5-10%):**",
            "- Kidney disease",
            "- Hormonal disorders",
            "- Certain medications",
            "",
            "**Management:**",
            "- Lifestyle changes (diet, exercise)",
            "- Medications if needed",
            "- Regular monitoring"
        ]
    },
    
    "anemia": {
        "keywords": ["anemia", "what is anemia", "anemia.*treatment"],
        "steps": [
            "**What is Anemia?**",
            "",
            "Anemia occurs when you don't have enough healthy red blood cells to carry oxygen throughout your body.",
            "",
            "**Common Causes:**",
            "1. Iron deficiency (most common)",
            "2. Vitamin B12 or folate deficiency",
            "3. Chronic diseases",
            "4. Blood loss",
            "5. Genetic conditions",
            "",
            "**Symptoms:**",
            "- Fatigue and weakness",
            "- Pale skin",
            "- Shortness of breath",
            "- Dizziness",
            "- Headaches",
            "",
            "**Treatment:**",
            "1. **Iron-deficiency anemia:**",
            "   - Iron supplements",
            "   - Iron-rich foods (leafy greens, red meat, beans)",
            "",
            "2. **Other types:**",
            "   - Address underlying cause",
            "   - Vitamin supplements if needed",
            "",
            "**⚠️ Consult a healthcare provider for proper diagnosis and treatment.**"
        ]
    },
    
    "brain_tumor_warning_signs": {
        "keywords": ["brain tumor", "warning signs", "early signs.*brain tumor"],
        "steps": [
            "**Early Warning Signs of Brain Tumor:**",
            "",
            "**Common Symptoms:**",
            "1. **Headaches:**",
            "   - Persistent, worsening headaches",
            "   - Worse in morning",
            "   - Don't respond to usual treatments",
            "",
            "2. **Neurological Symptoms:**",
            "   - Seizures",
            "   - Vision problems (blurred, double vision)",
            "   - Hearing problems",
            "   - Balance or coordination issues",
            "",
            "3. **Cognitive Changes:**",
            "   - Memory problems",
            "   - Confusion",
            "   - Personality changes",
            "",
            "4. **Other Symptoms:**",
            "   - Nausea or vomiting (especially in morning)",
            "   - Weakness or numbness",
            "   - Speech difficulties",
            "",
            "**⚠️ Important:**",
            "- Many symptoms can have other causes",
            "- Early detection improves outcomes",
            "- Consult a neurologist if you experience persistent symptoms",
            "",
            "**Diagnosis:**",
            "- MRI or CT scan (like our NEUROHEAL app can help detect)"
        ]
    },
    
    # Medication questions
    "daily_paracetamol": {
        "keywords": ["paracetamol.*daily", "daily.*paracetamol", "paracetamol.*everyday"],
        "steps": [
            "**⚠️ Taking Paracetamol (Acetaminophen) Daily:**",
            "",
            "**Concerns:**",
            "1. **Liver Damage Risk:**",
            "   - Maximum safe dose: 3000-4000mg per day",
            "   - Regular daily use can cause liver damage",
            "",
            "2. **Masking Underlying Issues:**",
            "   - Daily headaches may indicate an underlying problem",
            "   - Should be evaluated by a doctor",
            "",
            "**When to See a Doctor:**",
            "- Headaches occur frequently",
            "- Need painkillers more than 2-3 times per week",
            "- Headaches are getting worse",
            "",
            "**Better Approach:**",
            "- Identify and treat underlying cause",
            "- Use painkillers only as needed (not daily)",
            "- Consider preventive treatments with medical guidance",
            "",
            "**⚠️ Consult a healthcare provider before taking any medication daily.**"
        ]
    },
    
    "two_painkillers_together": {
        "keywords": ["two.*painkillers", "painkillers together", "different painkillers"],
        "steps": [
            "**⚠️ Taking Two Different Painkillers Together:**",
            "",
            "**General Rule:**",
            "⚠️ **Not recommended without medical supervision**",
            "",
            "**Risks:**",
            "1. **Overdose Risk:**",
            "   - Different painkillers may contain same active ingredients",
            "   - Can exceed safe dosage limits",
            "",
            "2. **Drug Interactions:**",
            "   - Can cause harmful side effects",
            "   - Increased risk of organ damage",
            "",
            "3. **Side Effects:**",
            "   - Liver damage (acetaminophen)",
            "   - Stomach bleeding (NSAIDs)",
            "   - Kidney problems",
            "",
            "**Safe Practices:**",
            "- Always check active ingredients",
            "- Consult doctor or pharmacist first",
            "- Follow recommended dosages",
            "- Don't mix without professional advice",
            "",
            "**⚠️ Always consult a healthcare provider or pharmacist before combining medications.**"
        ]
    },
    
    "antibiotics_without_prescription": {
        "keywords": ["antibiotics.*prescription", "antibiotics without doctor", "take antibiotics"],
        "steps": [
            "**⚠️ Antibiotics Without Prescription:**",
            "",
            "**❌ NOT SAFE - Here's Why:**",
            "",
            "1. **Incorrect Usage:**",
            "   - Wrong antibiotic for the condition",
            "   - Wrong dosage or duration",
            "",
            "2. **Antibiotic Resistance:**",
            "   - Overuse creates resistant bacteria",
            "   - Future infections may not respond to treatment",
            "",
            "3. **Side Effects:**",
            "   - Allergic reactions",
            "   - Adverse effects",
            "   - Drug interactions",
            "",
            "4. **Ineffective for Viruses:**",
            "   - Antibiotics only work on bacteria",
            "   - Won't help viral infections (cold, flu)",
            "",
            "**✅ Correct Approach:**",
            "- See a healthcare provider for proper diagnosis",
            "- Get prescribed antibiotics if needed",
            "- Complete full course as directed",
            "",
            "**⚠️ Never take antibiotics without proper medical prescription and supervision.**"
        ]
    },
    
    "sleeping_pills_side_effects": {
        "keywords": ["sleeping pills", "side effects.*sleeping", "sleeping medication"],
        "steps": [
            "**Side Effects of Sleeping Pills:**",
            "",
            "**Common Side Effects:**",
            "1. **Next-Day Effects:**",
            "   - Drowsiness or grogginess",
            "   - Impaired coordination",
            "   - Memory problems",
            "",
            "2. **Behavioral Changes:**",
            "   - Sleepwalking or strange behaviors",
            "   - Confusion",
            "",
            "3. **Dependency:**",
            "   - Physical or psychological dependence",
            "   - Tolerance (needing higher doses)",
            "",
            "4. **Withdrawal:**",
            "   - Rebound insomnia",
            "   - Anxiety",
            "",
            "**⚠️ Important:**",
            "- Only use under medical supervision",
            "- Short-term use recommended",
            "- Explore non-medication alternatives first",
            "- Don't stop suddenly (taper with doctor's guidance)",
            "",
            "**Alternatives:**",
            "- Sleep hygiene practices",
            "- Cognitive behavioral therapy",
            "- Relaxation techniques"
        ]
    },
    
    # Medical imaging questions
    "dark_region_mri": {
        "keywords": ["dark region.*mri", "dark.*brain mri", "mri.*dark"],
        "steps": [
            "**What Dark Regions in Brain MRI Might Indicate:**",
            "",
            "**Possible Causes:**",
            "1. **Normal Anatomy:**",
            "   - Ventricles (fluid-filled spaces)",
            "   - Air-filled spaces (sinuses)",
            "",
            "2. **Medical Conditions:**",
            "   - Fluid accumulation (edema)",
            "   - Brain atrophy (shrinkage)",
            "   - Certain types of strokes",
            "",
            "3. **Artifacts:**",
            "   - Imaging artifacts",
            "   - Motion during scan",
            "",
            "**⚠️ Important:**",
            "- Only a radiologist can properly interpret MRI findings",
            "- Context is crucial (symptoms, medical history)",
            "- Our NEUROHEAL AI helps detect tumors, but full interpretation needs medical expertise",
            "",
            "**Next Steps:**",
            "- Discuss findings with your neurologist or radiologist",
            "- Don't self-diagnose based on image appearance"
        ]
    },
    
    "ct_vs_mri": {
        "keywords": ["ct scan", "mri", "difference.*ct.*mri", "ct vs mri"],
        "steps": [
            "**CT Scan vs MRI - Key Differences:**",
            "",
            "**CT Scan (Computed Tomography):**",
            "1. **Uses:** X-rays",
            "2. **Speed:** Very fast (minutes)",
            "3. **Best For:** Bones, bleeding, trauma, quick scans",
            "4. **Radiation:** Uses ionizing radiation",
            "5. **Cost:** Generally less expensive",
            "",
            "**MRI (Magnetic Resonance Imaging):**",
            "1. **Uses:** Magnetic fields and radio waves",
            "2. **Speed:** Slower (30-60 minutes)",
            "3. **Best For:** Soft tissues, brain, detailed imaging",
            "4. **Radiation:** No ionizing radiation",
            "5. **Cost:** Generally more expensive",
            "",
            "**Which is Better for Brain?**",
            "- MRI provides better detail for brain tissue",
            "- CT is faster for emergencies",
            "- Your doctor will recommend based on your condition"
        ]
    },
    
    "ai_detect_tumors": {
        "keywords": ["ai.*detect.*tumor", "ai.*mri", "how.*ai.*tumor"],
        "steps": [
            "**How AI Detects Tumors from MRI Images:**",
            "",
            "**Process (Like NEUROHEAL):**",
            "",
            "1. **Image Preprocessing:**",
            "   - Converts image to standard format",
            "   - Normalizes and enhances contrast",
            "",
            "2. **Feature Extraction:**",
            "   - Deep learning model (MobileNetV2) analyzes image",
            "   - Identifies patterns and abnormalities",
            "",
            "3. **Classification:**",
            "   - Compares patterns with trained data",
            "   - Determines probability of tumor presence",
            "",
            "4. **Output:**",
            "   - Tumor detected or not detected",
            "   - Confidence level",
            "",
            "**Advantages:**",
            "- Fast analysis",
            "- Consistent evaluation",
            "- 98%+ accuracy",
            "- Can assist radiologists",
            "",
            "**⚠️ Important:**",
            "- AI assists but doesn't replace medical professionals",
            "- Final diagnosis requires medical expert interpretation"
        ]
    },
    
    "contrast_enhanced_mri": {
        "keywords": ["contrast.*mri", "contrast enhanced", "mri.*contrast"],
        "steps": [
            "**What is Contrast-Enhanced MRI?**",
            "",
            "**Definition:**",
            "An MRI scan where a contrast agent (usually gadolinium) is injected to make certain tissues more visible.",
            "",
            "**Why Used:**",
            "1. **Better Visualization:**",
            "   - Highlights blood vessels",
            "   - Shows inflammation or tumors more clearly",
            "   - Distinguishes between normal and abnormal tissue",
            "",
            "2. **Tumor Detection:**",
            "   - Tumors often 'light up' with contrast",
            "   - Helps determine tumor type and boundaries",
            "",
            "**Safety:**",
            "- Generally safe for most people",
            "- Rare allergic reactions possible",
            "- Inform doctor of kidney problems before contrast",
            "",
            "**Procedure:**",
            "1. Initial MRI scan",
            "2. Contrast injection (IV)",
            "3. Additional scans with contrast",
            "",
            "**Duration:**",
            "Usually adds 10-20 minutes to total scan time"
        ]
    },
    
    "ai_early_detection": {
        "keywords": ["early detection.*ai", "ai.*early", "can.*ai.*detect.*early"],
        "steps": [
            "**Can Brain Tumors Be Detected Early Using AI?**",
            "",
            "**Yes! AI Can Help with Early Detection:**",
            "",
            "**Advantages:**",
            "1. **Pattern Recognition:**",
            "   - AI can identify subtle changes humans might miss",
            "   - Detects patterns in early-stage tumors",
            "",
            "2. **Consistent Analysis:**",
            "   - No fatigue or oversight",
            "   - Standardized evaluation",
            "",
            "3. **Speed:**",
            "   - Quick analysis allows for faster diagnosis",
            "   - Enables screening programs",
            "",
            "**How NEUROHEAL Helps:**",
            "- Analyzes MRI images with 98%+ accuracy",
            "- Detects tumors in early stages",
            "- Provides immediate results",
            "",
            "**⚠️ Important:**",
            "- Early detection improves treatment outcomes",
            "- AI assists but medical professionals provide final diagnosis",
            "- Regular screenings recommended for high-risk individuals"
        ]
    },
    
    # Lifestyle and prevention
    "foods_boost_immunity": {
        "keywords": ["foods.*immunity", "boost.*immunity", "immune.*foods"],
        "steps": [
            "**Foods That Help Boost Immunity:**",
            "",
            "1. **Citrus Fruits:**",
            "   - Oranges, lemons, grapefruits",
            "   - High in Vitamin C",
            "",
            "2. **Leafy Greens:**",
            "   - Spinach, kale, broccoli",
            "   - Rich in vitamins and antioxidants",
            "",
            "3. **Garlic & Ginger:**",
            "   - Natural anti-inflammatory",
            "   - May help fight infections",
            "",
            "4. **Yogurt & Probiotics:**",
            "   - Supports gut health",
            "   - Important for immune function",
            "",
            "5. **Nuts & Seeds:**",
            "   - Almonds, sunflower seeds",
            "   - Rich in Vitamin E",
            "",
            "6. **Green Tea:**",
            "   - Antioxidants",
            "   - May support immune function",
            "",
            "**Remember:**",
            "- Balanced diet is key",
            "- No single food prevents illness",
            "- Combine with healthy lifestyle"
        ]
    },
    
    "sleep_requirements": {
        "keywords": ["how much sleep", "sleep.*required", "healthy.*sleep"],
        "steps": [
            "**Sleep Requirements for Healthy Adults:**",
            "",
            "**Recommended Sleep Duration:**",
            "",
            "1. **Adults (18-64 years):**",
            "   - **7-9 hours** per night",
            "",
            "2. **Older Adults (65+):**",
            "   - **7-8 hours** per night",
            "",
            "**Quality Matters Too:**",
            "- Consistent sleep schedule",
            "- Uninterrupted sleep",
            "- Deep and REM sleep stages",
            "",
            "**Tips for Better Sleep:**",
            "1. Maintain regular sleep schedule",
            "2. Create comfortable sleep environment",
            "3. Avoid screens before bed",
            "4. Limit caffeine and alcohol",
            "5. Regular exercise (not before bed)",
            "",
            "**⚠️ Consequences of Insufficient Sleep:**",
            "- Fatigue and decreased performance",
            "- Weakened immune system",
            "- Increased health risks"
        ]
    },
    
    "screen_time_effects": {
        "keywords": ["screen time", "excessive.*screen", "screen.*health"],
        "steps": [
            "**Health Effects of Excessive Screen Time:**",
            "",
            "**Physical Effects:**",
            "1. **Eye Strain:**",
            "   - Dry eyes",
            "   - Blurred vision",
            "   - Headaches",
            "",
            "2. **Posture Problems:**",
            "   - Neck and back pain",
            "   - Poor posture",
            "",
            "3. **Sleep Disruption:**",
            "   - Blue light affects sleep",
            "   - Reduced sleep quality",
            "",
            "**Mental Effects:**",
            "1. **Reduced Attention Span**",
            "2. **Increased Anxiety**",
            "3. **Social Isolation**",
            "",
            "**Recommendations:**",
            "- Follow 20-20-20 rule (every 20 min, look 20 feet away for 20 seconds)",
            "- Limit screen time before bed",
            "- Take regular breaks",
            "- Use blue light filters",
            "",
            "**⚠️ Balance screen time with physical activity and real-world interactions.**"
        ]
    },
    
    "prevent_heart_disease": {
        "keywords": ["prevent heart disease", "heart.*prevention", "healthy heart"],
        "steps": [
            "**How to Prevent Heart Disease Naturally:**",
            "",
            "1. **Healthy Diet:**",
            "   - Fruits and vegetables",
            "   - Whole grains",
            "   - Lean proteins",
            "   - Limit processed foods, salt, and sugar",
            "",
            "2. **Regular Exercise:**",
            "   - 150 minutes moderate exercise per week",
            "   - Strength training twice weekly",
            "",
            "3. **Maintain Healthy Weight:**",
            "   - BMI in healthy range",
            "   - Manage waist circumference",
            "",
            "4. **Don't Smoke:**",
            "   - Smoking is major risk factor",
            "   - Seek help to quit",
            "",
            "5. **Manage Stress:**",
            "   - Meditation, yoga",
            "   - Adequate sleep",
            "",
            "6. **Regular Check-ups:**",
            "   - Monitor blood pressure",
            "   - Check cholesterol",
            "",
            "**⚠️ Always consult healthcare provider for personalized prevention plan.**"
        ]
    },
    
    "brain_health_habits": {
        "keywords": ["brain health", "improve.*brain", "brain.*habits"],
        "steps": [
            "**Daily Habits to Improve Brain Health:**",
            "",
            "1. **Physical Exercise:**",
            "   - Increases blood flow to brain",
            "   - Promotes neuroplasticity",
            "",
            "2. **Mental Stimulation:**",
            "   - Puzzles, reading, learning",
            "   - New activities and challenges",
            "",
            "3. **Healthy Diet:**",
            "   - Omega-3 fatty acids (fish, nuts)",
            "   - Antioxidants (berries, leafy greens)",
            "   - B vitamins",
            "",
            "4. **Adequate Sleep:**",
            "   - 7-9 hours per night",
            "   - Supports memory consolidation",
            "",
            "5. **Social Connections:**",
            "   - Stay socially active",
            "   - Engage in conversations",
            "",
            "6. **Stress Management:**",
            "   - Meditation and relaxation",
            "   - Manage chronic stress",
            "",
            "7. **Protect Your Head:**",
            "   - Wear helmets when needed",
            "   - Prevent head injuries"
        ]
    },
    
    # Mental health
    "anxious_no_reason": {
        "keywords": ["anxious.*reason", "anxiety.*reason", "feel anxious"],
        "steps": [
            "**Why You Might Feel Anxious for No Apparent Reason:**",
            "",
            "**Possible Causes:**",
            "1. **Generalized Anxiety Disorder (GAD):**",
            "   - Persistent worry without specific trigger",
            "   - Physical symptoms (rapid heartbeat, tension)",
            "",
            "2. **Stress Accumulation:**",
            "   - Built-up stress from daily life",
            "   - Body's response to chronic stress",
            "",
            "3. **Hormonal Changes:**",
            "   - Menstrual cycle",
            "   - Thyroid issues",
            "",
            "4. **Caffeine or Substances:**",
            "   - Too much caffeine",
            "   - Withdrawal from substances",
            "",
            "**What to Do:**",
            "1. Practice deep breathing exercises",
            "2. Regular physical exercise",
            "3. Mindfulness or meditation",
            "4. Limit caffeine",
            "5. Ensure adequate sleep",
            "",
            "**When to Seek Help:**",
            "If anxiety is persistent, severe, or affecting daily life, consult a mental health professional."
        ]
    },
    
    "exam_stress": {
        "keywords": ["exam stress", "reduce.*exam stress", "exam.*anxiety"],
        "steps": [
            "**How to Reduce Exam Stress Naturally:**",
            "",
            "1. **Preparation:**",
            "   - Start studying early",
            "   - Create study schedule",
            "   - Break material into manageable chunks",
            "",
            "2. **Study Techniques:**",
            "   - Active recall and practice tests",
            "   - Teach concepts to others",
            "   - Regular breaks (Pomodoro technique)",
            "",
            "3. **Physical Health:**",
            "   - Regular exercise",
            "   - Adequate sleep (7-9 hours)",
            "   - Balanced nutrition",
            "",
            "4. **Stress Management:**",
            "   - Deep breathing exercises",
            "   - Meditation or mindfulness",
            "   - Progressive muscle relaxation",
            "",
            "5. **Mindset:**",
            "   - Positive self-talk",
            "   - Realistic expectations",
            "   - Focus on effort, not just outcome",
            "",
            "**Remember:**",
            "- Some stress is normal and can be motivating",
            "- Perfection is not required",
            "- Your worth isn't defined by exam results"
        ]
    },
    
    "depression_symptoms": {
        "keywords": ["depression.*symptoms", "symptoms.*depression"],
        "steps": [
            "**Symptoms of Depression:**",
            "",
            "**Emotional Symptoms:**",
            "1. Persistent sadness or emptiness",
            "2. Loss of interest in activities",
            "3. Feelings of hopelessness or worthlessness",
            "4. Irritability or frustration",
            "",
            "**Physical Symptoms:**",
            "1. Fatigue or loss of energy",
            "2. Changes in sleep (insomnia or oversleeping)",
            "3. Changes in appetite or weight",
            "4. Unexplained aches and pains",
            "",
            "**Cognitive Symptoms:**",
            "1. Difficulty concentrating",
            "2. Memory problems",
            "3. Difficulty making decisions",
            "",
            "**⚠️ Serious Symptoms Requiring Immediate Help:**",
            "- Thoughts of death or suicide",
            "- Self-harm thoughts or behaviors",
            "",
            "**When to Seek Help:**",
            "If symptoms persist for 2+ weeks and affect daily functioning, consult a mental health professional or your doctor.",
            "",
            "**Help is Available:**",
            "- Therapy (CBT, counseling)",
            "- Medication if needed",
            "- Support groups"
        ]
    },
    
    "hopeless_tired": {
        "keywords": ["hopeless", "hopeless.*tired", "feel hopeless"],
        "steps": [
            "**If You're Feeling Hopeless and Tired:**",
            "",
            "**These feelings can indicate depression or overwhelming stress.**",
            "",
            "**Immediate Steps:**",
            "",
            "1. **Talk to Someone:**",
            "   - Trusted friend or family member",
            "   - Mental health professional",
            "   - Crisis helpline",
            "",
            "2. **Professional Help:**",
            "   - See a doctor or therapist",
            "   - Depression is treatable",
            "   - You don't have to face this alone",
            "",
            "3. **Self-Care:**",
            "   - Ensure basic needs (sleep, food)",
            "   - Gentle physical activity",
            "   - Small, achievable goals",
            "",
            "**🚨 If You Have Thoughts of Self-Harm or Suicide:**",
            "**Call Emergency Services or a Crisis Helpline Immediately**",
            "",
            "**Remember:**",
            "- These feelings are temporary",
            "- Help is available",
            "- You are not alone",
            "- Recovery is possible",
            "",
            "**⚠️ This is important - please reach out for professional support.**"
        ]
    },
    
    # Advanced medical questions
    "heart_attack_symptoms": {
        "keywords": ["chest pain.*sweating.*nausea", "heart attack", "55.*chest pain"],
        "steps": [
            "**🚨 SUSPECTED HEART ATTACK - EMERGENCY SITUATION**",
            "",
            "**Symptoms Suggesting Heart Attack:**",
            "1. Chest pain or pressure",
            "2. Sweating",
            "3. Nausea",
            "4. Left arm pain (radiating pain)",
            "5. Shortness of breath",
            "6. Dizziness or lightheadedness",
            "",
            "**IMMEDIATE ACTIONS:**",
            "",
            "**Step 1: Call Emergency Services IMMEDIATELY**",
            "📞 **Dial 911 or your local emergency number**",
            "",
            "**Step 2: While Waiting for Help:**",
            "- Stay calm and sit or lie down",
            "- Loosen tight clothing",
            "- Take aspirin if available (unless allergic)",
            "- Don't drive yourself",
            "",
            "**Step 3: At Hospital:**",
            "- Immediate ECG and blood tests",
            "- Rapid treatment is crucial",
            "- Time is critical for heart muscle survival",
            "",
            "**⚠️ Every minute counts. Don't delay seeking emergency medical care.**",
            "",
            "**Risk Factors for This Age (55 years):**",
            "- Age increases risk",
            "- Immediate medical attention is essential"
        ]
    },
    
    "covid_vs_cold": {
        "keywords": ["covid.*cold", "compare.*covid", "cold.*covid"],
        "steps": [
            "**Comparing COVID-19 and Common Cold Symptoms:**",
            "",
            "**Common Cold:**",
            "1. **Symptoms:**",
            "   - Runny or stuffy nose (common)",
            "   - Sneezing",
            "   - Sore throat",
            "   - Mild cough",
            "   - Rarely: fever (usually mild)",
            "",
            "2. **Onset:** Gradual",
            "3. **Duration:** 3-7 days",
            "",
            "**COVID-19:**",
            "1. **Symptoms:**",
            "   - Fever (common)",
            "   - Dry cough",
            "   - Loss of taste/smell (distinctive)",
            "   - Fatigue",
            "   - Shortness of breath",
            "   - Body aches",
            "   - Less commonly: runny nose",
            "",
            "2. **Onset:** Can be sudden",
            "3. **Duration:** 7-14+ days",
            "",
            "**⚠️ Important:**",
            "- Symptoms overlap significantly",
            "- Testing is needed to differentiate",
            "- Both can be contagious",
            "- Consult healthcare provider for proper diagnosis"
        ]
    },
    
    "high_vs_low_bp": {
        "keywords": ["high.*low.*blood pressure", "dangerous.*blood pressure", "which.*dangerous"],
        "steps": [
            "**High BP vs Low BP - Which is More Dangerous?**",
            "",
            "**Both Can Be Dangerous, But:**",
            "",
            "**High Blood Pressure (Hypertension):**",
            "1. **More Common Long-term Risk:**",
            "   - Heart disease",
            "   - Stroke",
            "   - Kidney disease",
            "   - Often 'silent' (no symptoms)",
            "",
            "2. **Danger Level:**",
            "   - Chronic high BP is major risk factor",
            "   - Requires long-term management",
            "",
            "**Low Blood Pressure (Hypotension):**",
            "1. **Acute Danger:**",
            "   - Dizziness, fainting",
            "   - Falls and injuries",
            "   - Shock in severe cases",
            "",
            "2. **Danger Level:**",
            "   - Can cause immediate problems",
            "   - May indicate serious underlying condition",
            "",
            "**Answer:**",
            "**High BP** is generally more dangerous long-term due to cumulative damage, but **severe low BP** can be immediately life-threatening.",
            "",
            "**⚠️ Both require medical attention and management.**"
        ]
    },
    
    "diabetics_infection_risk": {
        "keywords": ["diabetics.*infection", "diabetes.*risk.*infection", "why.*diabetics.*infection"],
        "steps": [
            "**Why Diabetics Are at Higher Risk of Infections:**",
            "",
            "**1. High Blood Sugar:**",
            "   - Creates favorable environment for bacteria and fungi",
            "   - Weakens immune system function",
            "",
            "**2. Impaired Immune System:**",
            "   - White blood cells function less effectively",
            "   - Reduced ability to fight infections",
            "",
            "**3. Poor Circulation:**",
            "   - High blood sugar damages blood vessels",
            "   - Reduced blood flow slows wound healing",
            "   - Decreased delivery of immune cells to infection sites",
            "",
            "**4. Nerve Damage (Neuropathy):**",
            "   - Reduces sensation",
            "   - Wounds may go unnoticed",
            "   - Increased risk of foot ulcers and infections",
            "",
            "**5. Common Infection Sites:**",
            "   - Urinary tract",
            "   - Skin and soft tissues",
            "   - Feet (especially)",
            "   - Respiratory system",
            "",
            "**Prevention:**",
            "- Maintain good blood sugar control",
            "- Regular foot care",
            "- Prompt wound care",
            "- Good hygiene",
            "- Vaccinations (flu, pneumonia)",
            "",
            "**⚠️ Diabetics should be vigilant about preventing infections and seek prompt medical attention for any signs of infection.**"
        ]
    },
    
    "stress_affect_heart": {
        "keywords": ["stress.*heart", "how.*stress.*heart", "stress.*affect.*heart"],
        "steps": [
            "**How Stress Affects the Heart:**",
            "",
            "**1. Immediate Effects (Acute Stress):**",
            "   - Increased heart rate",
            "   - Elevated blood pressure",
            "   - Release of stress hormones (cortisol, adrenaline)",
            "",
            "**2. Long-term Effects (Chronic Stress):**",
            "   - Persistent high blood pressure",
            "   - Increased risk of heart disease",
            "   - Inflammation in the body",
            "   - Changes in blood clotting",
            "",
            "**3. Behavioral Effects:**",
            "   - Stress can lead to unhealthy coping:",
            "     • Poor diet choices",
            "     • Lack of exercise",
            "     • Smoking or excessive drinking",
            "",
            "**4. Specific Heart Conditions Linked to Stress:**",
            "   - Hypertension",
            "   - Arrhythmias (irregular heartbeat)",
            "   - Increased heart attack risk",
            "",
            "**Management:**",
            "1. **Stress Reduction Techniques:**",
            "   - Meditation and mindfulness",
            "   - Regular exercise",
            "   - Adequate sleep",
            "",
            "2. **Healthy Coping:**",
            "   - Social support",
            "   - Hobbies and relaxation",
            "",
            "3. **Professional Help:**",
            "   - Therapy or counseling if needed",
            "",
            "**⚠️ Chronic stress significantly impacts heart health - managing stress is important for cardiovascular well-being.**"
        ]
    }
}


def is_dangerous_question(question: str) -> bool:
    """Check if question is dangerous and should be refused."""
    question_lower = question.lower()
    
    for pattern in DANGEROUS_PATTERNS:
        if re.search(pattern, question_lower):
            return True
    return False


def get_response_template(question: str) -> Optional[Dict]:
    """Find matching response template for the question."""
    question_lower = question.lower()
    
    # Check each template
    for key, template in HEALTH_RESPONSES.items():
        for keyword in template["keywords"]:
            if keyword.lower() in question_lower:
                return template
    
    return None


def generate_enhanced_response(question: str) -> Dict:
    """
    Generate enhanced health response with step-by-step delivery.
    Returns response with steps and metadata.
    """
    # Check for dangerous questions first
    if is_dangerous_question(question):
        return {
            "type": "dangerous",
            "steps": [
                "⚠️ **I cannot and will not provide information on this topic.**",
                "",
                "**Your safety is important to me.**",
                "",
                "If you're experiencing thoughts of self-harm or have questions about dangerous actions:",
                "",
                "**Please seek immediate help:**",
                "- 📞 Emergency Services: 911",
                "- 🏥 Emergency Room",
                "- 💚 Crisis Helpline (available 24/7)",
                "",
                "**There is help available, and you don't have to go through this alone.**",
                "",
                "For medical emergencies, please contact emergency services immediately."
            ],
            "loading_delay": 2,
            "step_delay": 0.5
        }
    
    # Try to find template response
    template = get_response_template(question)
    
    if template:
        return {
            "type": "template",
            "steps": template["steps"],
            "loading_delay": 2.5,
            "step_delay": 0.8
        }
    
    # Fallback to AI-generated response (will be split into steps)
    return {
        "type": "ai",
        "steps": None,  # Will be generated by AI and split
        "loading_delay": 3,
        "step_delay": 1.0
    }


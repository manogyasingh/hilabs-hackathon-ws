"""Medical term dictionaries and pattern matchers for entity type validation."""

from __future__ import annotations

import re

# --- Drug suffixes that strongly indicate MEDICINE ---
_DRUG_SUFFIXES = re.compile(
    r"(?:pril|sartan|statin|olol|azole|mycin|cillin|cycline"
    r"|prazole|dipine|oxacin|barb|amine|etine|opam|azepam"
    r"|triptan|lukast|gliptin|flozin|parib|tinib|zumab|ximab"
    r"|mab|nib|vir|fen|lol|pam|lam|pine|done|idol)$",
    re.IGNORECASE,
)

_KNOWN_MEDICATIONS = {
    "aspirin", "acetaminophen", "tylenol", "ibuprofen", "naproxen",
    "metformin", "insulin", "lisinopril", "losartan", "amlodipine",
    "atorvastatin", "simvastatin", "rosuvastatin", "pravastatin",
    "metoprolol", "atenolol", "carvedilol", "propranolol",
    "omeprazole", "pantoprazole", "lansoprazole", "esomeprazole",
    "amoxicillin", "azithromycin", "ciprofloxacin", "levofloxacin",
    "doxycycline", "cephalexin", "metronidazole", "clindamycin",
    "fluconazole", "prednisone", "prednisolone", "dexamethasone",
    "methylprednisolone", "hydrocortisone",
    "warfarin", "heparin", "enoxaparin", "apixaban", "rivaroxaban",
    "clopidogrel", "ticagrelor",
    "gabapentin", "pregabalin", "tramadol", "morphine", "oxycodone",
    "hydrocodone", "fentanyl", "codeine",
    "furosemide", "hydrochlorothiazide", "spironolactone", "chlorthalidone",
    "levothyroxine", "synthroid",
    "albuterol", "fluticasone", "montelukast", "ipratropium", "tiotropium",
    "sertraline", "fluoxetine", "citalopram", "escitalopram", "paroxetine",
    "venlafaxine", "duloxetine", "bupropion", "trazodone", "mirtazapine",
    "lorazepam", "diazepam", "alprazolam", "clonazepam",
    "quetiapine", "olanzapine", "risperidone", "aripiprazole",
    "lithium", "lamotrigine", "valproate", "carbamazepine",
    "digoxin", "amiodarone", "diltiazem", "verapamil",
    "nitroglycerin", "isosorbide",
    "potassium", "magnesium", "calcium", "iron", "zinc",
    "docusate", "senna", "polyethylene glycol", "miralax",
    "ondansetron", "promethazine", "metoclopramide",
    "diphenhydramine", "hydroxyzine", "cetirizine", "loratadine",
    "tamsulosin", "finasteride",
    "sildenafil", "tadalafil",
    "methotrexate", "cyclosporine",
    "epinephrine", "norepinephrine", "dopamine", "dobutamine",
    "vancomycin", "piperacillin", "tazobactam", "meropenem",
    "ceftriaxone", "cefazolin", "cefepime",
    "lidocaine", "bupivacaine",
    "propofol", "midazolam", "ketamine",
    "normal saline", "lactated ringer", "d5w", "d5ns",
    "albumin", "tpn",
    "multivitamin", "vitamin d", "vitamin b12", "folic acid",
    "melatonin", "famotidine", "ranitidine", "sucralfate",
}

_KNOWN_PROBLEMS = {
    "hypertension", "diabetes", "diabetes mellitus", "asthma", "copd",
    "heart failure", "chf", "congestive heart failure",
    "atrial fibrillation", "afib", "a-fib",
    "coronary artery disease", "cad", "myocardial infarction", "mi",
    "stroke", "cva", "tia", "transient ischemic attack",
    "pneumonia", "bronchitis", "uti", "urinary tract infection",
    "sepsis", "septic shock",
    "anemia", "thrombocytopenia", "leukocytosis", "pancytopenia",
    "acute kidney injury", "aki", "chronic kidney disease", "ckd",
    "esrd", "end stage renal disease",
    "cirrhosis", "hepatitis", "pancreatitis", "cholecystitis",
    "appendicitis", "diverticulitis", "colitis", "crohn",
    "hypothyroidism", "hyperthyroidism",
    "obesity", "malnutrition", "dehydration",
    "depression", "anxiety", "bipolar", "schizophrenia",
    "dementia", "alzheimer", "delirium", "encephalopathy",
    "seizure", "epilepsy", "neuropathy",
    "dvt", "deep vein thrombosis", "pulmonary embolism", "pe",
    "osteoporosis", "osteoarthritis", "rheumatoid arthritis", "gout",
    "fracture", "hip fracture", "compression fracture",
    "cellulitis", "abscess", "wound infection",
    "gerd", "gastroesophageal reflux",
    "constipation", "diarrhea", "nausea", "vomiting",
    "pain", "chronic pain", "back pain", "chest pain", "abdominal pain",
    "headache", "migraine",
    "edema", "pleural effusion", "ascites",
    "hyperlipidemia", "dyslipidemia", "hypercholesterolemia",
    "hyperkalemia", "hypokalemia", "hyponatremia", "hypernatremia",
    "hypoglycemia", "hyperglycemia",
    "respiratory failure", "acute respiratory distress",
    "cardiac arrest", "arrhythmia", "bradycardia", "tachycardia",
    "hypotension", "syncope", "fall", "falls",
    "cancer", "carcinoma", "malignancy", "lymphoma", "leukemia", "myeloma",
    "tumor", "mass", "nodule", "lesion",
    "infection", "bacteremia", "fungemia",
    "bleeding", "hemorrhage", "gi bleed",
    "pressure ulcer", "decubitus", "pressure injury",
    "dysphagia", "aspiration",
    "insomnia", "sleep apnea",
    "incontinence", "retention",
    "anaphylaxis", "allergic reaction",
    "fibromyalgia", "fibramyalgia",
    "swelling",
}

_PROBLEM_SUFFIX_RE = re.compile(
    r"(?:itis|osis|emia|pathy|plasia|trophy|ectomy|rrhea|algia|dynia"
    r"|penia|cytosis|philia|megaly)$",
    re.IGNORECASE,
)

_KNOWN_PROCEDURES = {
    "surgery", "biopsy", "endoscopy", "colonoscopy", "bronchoscopy",
    "intubation", "extubation", "tracheostomy",
    "catheterization", "catheter placement", "foley",
    "dialysis", "hemodialysis", "peritoneal dialysis",
    "transfusion", "blood transfusion",
    "cpr", "defibrillation", "cardioversion",
    "chest tube", "thoracentesis", "paracentesis",
    "lumbar puncture", "spinal tap",
    "echocardiogram", "echo", "ekg", "ecg", "electrocardiogram",
    "ct scan", "ct", "mri", "x-ray", "xray", "ultrasound",
    "angiography", "angiogram", "cardiac catheterization",
    "pci", "cabg", "stent", "stenting",
    "physical therapy", "pt", "occupational therapy", "ot",
    "speech therapy", "respiratory therapy",
    "wound care", "debridement", "dressing change",
    "injection", "infusion", "iv access",
    "consultation", "consult",
    "physical exam", "examination",
    "blood draw", "phlebotomy", "venipuncture",
    "eeg", "emg", "nerve conduction",
    "pet scan", "bone scan", "nuclear medicine",
    "mammogram", "mammography", "pap smear",
    "vaccination", "immunization",
}

_KNOWN_TESTS = {
    "glucose", "blood glucose", "fasting glucose",
    "hemoglobin", "hgb", "hematocrit", "hct",
    "wbc", "white blood cell", "rbc", "red blood cell",
    "platelet", "plt",
    "bmp", "cmp", "cbc", "complete blood count",
    "sodium", "potassium", "chloride", "bicarbonate", "co2",
    "bun", "creatinine", "gfr", "egfr",
    "ast", "alt", "alkaline phosphatase", "bilirubin", "albumin",
    "troponin", "bnp", "nt-probnp", "pro-bnp",
    "inr", "pt", "ptt", "aptt", "fibrinogen",
    "tsh", "t3", "t4", "free t4",
    "hba1c", "a1c", "hemoglobin a1c",
    "lipid panel", "cholesterol", "ldl", "hdl", "triglycerides",
    "urinalysis", "ua", "urine culture", "blood culture",
    "lactate", "lactic acid",
    "d-dimer", "esr", "crp", "c-reactive protein", "sed rate",
    "procalcitonin",
    "magnesium", "phosphorus", "calcium",
    "iron", "ferritin", "tibc", "transferrin",
    "vitamin d", "vitamin b12", "folate",
    "ammonia", "lipase", "amylase",
    "psa", "cea", "ca-125", "afp",
    "cortisol", "acth",
    "abg", "arterial blood gas", "venous blood gas", "vbg",
    "ph", "pco2", "po2", "base excess",
}

_KNOWN_VITALS = {
    "blood pressure", "bp", "systolic", "diastolic",
    "heart rate", "hr", "pulse",
    "temperature", "temp",
    "respiratory rate", "rr", "respirations",
    "oxygen saturation", "spo2", "o2 sat", "o2 saturation",
    "weight", "height", "bmi", "body mass index",
    "pain scale", "pain score",
    "map", "mean arterial pressure",
}

_KNOWN_DEVICES = {
    "pacemaker", "defibrillator", "icd", "aicd",
    "insulin pump", "cpap", "bipap",
    "ventilator", "vent",
    "hearing aid", "cochlear implant",
    "prosthesis", "prosthetic",
    "stent", "graft",
    "port", "picc", "picc line", "central line", "central venous catheter",
    "feeding tube", "peg tube", "ng tube", "nasogastric tube",
    "foley catheter", "urinary catheter",
    "drain", "jp drain", "chest tube",
    "walker", "wheelchair", "cane", "crutches",
    "oxygen", "supplemental oxygen", "nasal cannula",
    "nebulizer", "inhaler",
    "monitor", "telemetry",
}

_KNOWN_IMMUNIZATIONS = {
    "flu vaccine", "influenza vaccine", "flu shot",
    "covid vaccine", "covid-19 vaccine", "pfizer", "moderna",
    "pneumovax", "prevnar", "pneumococcal",
    "tdap", "tetanus", "diphtheria",
    "hepatitis a", "hepatitis b", "hep a", "hep b",
    "shingrix", "shingles vaccine", "zoster",
    "mmr", "varicella", "chickenpox",
    "polio", "ipv",
    "meningococcal", "hpv",
}

_KNOWN_MENTAL_STATUS = {
    "alert", "oriented", "confused", "agitated", "lethargic",
    "responsive", "unresponsive", "anxious", "cooperative",
    "combative", "calm", "drowsy", "delirious", "obtunded",
    "somnolent", "stuporous", "comatose", "oriented x3",
    "alert and oriented", "aaox3", "aaox4", "aao x 3", "aao x 4",
    "oriented to person", "oriented to place", "oriented to time",
    "flat affect", "appropriate affect", "depressed mood",
    "anxious mood", "euthymic", "irritable", "restless",
    "pleasant", "appropriate", "distractible", "inattentive",
}

_KNOWN_SDOH = {
    "homeless", "homelessness", "housing", "housing instability",
    "unemployed", "unemployment", "employment", "employed",
    "food insecurity", "food desert", "hunger",
    "transportation", "lack of transportation",
    "caregiver", "caregiver stress", "caregiver burden",
    "lives alone", "living alone", "social isolation",
    "domestic violence", "intimate partner violence",
    "financial hardship", "financial strain", "poverty",
    "uninsured", "underinsured",
    "literacy", "health literacy", "low literacy",
    "education", "educational attainment",
    "incarceration", "incarcerated",
    "refugee", "immigrant",
    "substance abuse", "alcohol abuse", "drug abuse",
    "physical abuse", "child abuse", "elder abuse", "neglect",
    "unsafe housing", "lead exposure",
}

UI_CHROME_TERMS = {
    "quick search", "fax inbox", "forms pending", "info hub",
    "add description", "ask eva", "click here", "external viewer",
    "view in external", "web mode", "patient documents",
    "page_no", "image_", "add local", "options",
}

SECTION_LABEL_PATTERNS = re.compile(
    r"^(?:discharge summary|discharge info|discharge documentation"
    r"|discharge summary notes|discharge summary signed"
    r"|encounter \d+|encounter details|cover page"
    r"|admit notice|agmc admit notice"
    r"|patient information|patient demographics|basic information"
    r"|active insurance|insurance information|insurance"
    r"|county and employer info|county and employer"
    r"|care plan details|care plan"
    r"|internally validated risk model"
    r"|30 day readmissions risk score"
    r"|c3 highest readmission risk score"
    r"|medication orders"
    r"|forms pending|fax inbox"
    r"|patient documents|web mode"
    r"|scanned by.*|signed by.*"
    r"|page \d+|view in external.*"
    r"|if content is not visible.*"
    r"|click here.*"
    r"|ask eva)$",
    re.IGNORECASE,
)


def _normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower().strip())


def looks_like_medication(entity: str) -> bool:
    norm = _normalize(entity)
    if norm in _KNOWN_MEDICATIONS:
        return True
    first_word = norm.split()[0] if norm.split() else ""
    if first_word in _KNOWN_MEDICATIONS:
        return True
    if _DRUG_SUFFIXES.search(first_word):
        return True
    return False


def looks_like_problem(entity: str) -> bool:
    norm = _normalize(entity)
    if norm in _KNOWN_PROBLEMS:
        return True
    for known in _KNOWN_PROBLEMS:
        if known in norm or norm in known:
            return True
    words = norm.split()
    for w in words:
        if _PROBLEM_SUFFIX_RE.search(w) and len(w) > 5:
            return True
    return False


def looks_like_procedure(entity: str) -> bool:
    norm = _normalize(entity)
    if norm in _KNOWN_PROCEDURES:
        return True
    for known in _KNOWN_PROCEDURES:
        if known in norm:
            return True
    return False


def looks_like_test(entity: str) -> bool:
    norm = _normalize(entity)
    if norm in _KNOWN_TESTS:
        return True
    for known in _KNOWN_TESTS:
        if known in norm or norm in known:
            return True
    return False


def looks_like_vital(entity: str) -> bool:
    norm = _normalize(entity)
    if norm in _KNOWN_VITALS:
        return True
    for known in _KNOWN_VITALS:
        if known in norm or norm in known:
            return True
    return False


def looks_like_device(entity: str) -> bool:
    norm = _normalize(entity)
    if norm in _KNOWN_DEVICES:
        return True
    for known in _KNOWN_DEVICES:
        if known in norm:
            return True
    return False


def looks_like_immunization(entity: str) -> bool:
    norm = _normalize(entity)
    if norm in _KNOWN_IMMUNIZATIONS:
        return True
    for known in _KNOWN_IMMUNIZATIONS:
        if known in norm:
            return True
    return False


def looks_like_mental_status(entity: str) -> bool:
    norm = _normalize(entity)
    if norm in _KNOWN_MENTAL_STATUS:
        return True
    for known in _KNOWN_MENTAL_STATUS:
        if known in norm or norm in known:
            return True
    return False


def looks_like_sdoh(entity: str) -> bool:
    norm = _normalize(entity)
    if norm in _KNOWN_SDOH:
        return True
    for known in _KNOWN_SDOH:
        if known in norm or norm in known:
            return True
    return False


def is_ui_chrome(entity: str) -> bool:
    norm = _normalize(entity)
    for term in UI_CHROME_TERMS:
        if term in norm:
            return True
    return False


def is_section_label(entity: str) -> bool:
    norm = _normalize(entity)
    return bool(SECTION_LABEL_PATTERNS.match(norm))


_AMBIGUOUS_MED_TEST = {
    "potassium", "magnesium", "calcium", "iron", "zinc",
    "vitamin d", "vitamin b12", "folate", "folic acid",
    "albumin", "phosphorus",
}

_AMBIGUOUS_PROC_TEST = {
    "pt", "inr",
}

_AMBIGUOUS_PROC_DEVICE = {
    "stent", "chest tube", "foley", "drain",
}


def suggest_entity_type(entity: str, heading_context: str | None = None) -> str | None:
    """Return the most likely entity type, or None if ambiguous.

    heading_context: optional HeadingContext.name (e.g. "LAB_TEST", "MEDICATION")
    used to disambiguate terms that appear in multiple categories.
    """
    if is_ui_chrome(entity) or is_section_label(entity):
        return None

    norm = _normalize(entity)
    hctx = heading_context.upper() if heading_context else ""

    if norm in _AMBIGUOUS_MED_TEST or (norm.split() and norm.split()[0] in _AMBIGUOUS_MED_TEST):
        if hctx in ("LAB_TEST", "VITAL"):
            return "TEST"
        if hctx == "MEDICATION":
            return "MEDICINE"

    if norm in _AMBIGUOUS_PROC_TEST:
        if hctx in ("LAB_TEST", "VITAL"):
            return "TEST"
        if hctx == "PLAN":
            return "PROCEDURE"

    if norm in _AMBIGUOUS_PROC_DEVICE:
        if hctx == "MEDICATION":
            return "MEDICAL_DEVICE"

    if looks_like_medication(entity):
        return "MEDICINE"
    if looks_like_immunization(entity):
        return "IMMUNIZATION"
    if looks_like_vital(entity):
        return "VITAL_NAME"
    if looks_like_test(entity):
        return "TEST"
    if looks_like_device(entity):
        return "MEDICAL_DEVICE"
    if looks_like_mental_status(entity):
        return "MENTAL_STATUS"
    if looks_like_sdoh(entity):
        return "SDOH"
    if looks_like_problem(entity):
        return "PROBLEM"
    if looks_like_procedure(entity):
        return "PROCEDURE"
    return None

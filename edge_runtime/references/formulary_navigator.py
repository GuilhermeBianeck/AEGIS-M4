"""Domains 07-08 — Austere Clinical Condition Spine, Drug Monograph Search, Comparator & Offline OpenFDA Importer.

Provides Project NOMAD's `ConditionService` + `DrugReferenceService` capabilities natively on SQLite
with bilingual PT/EN support AND strict AEGIS-M4 Law-1/Law-2/Domain-08 safety invariants:
  1. 16 Bilingual (EN + PT) Austere Clinical Conditions prioritizing non-drug first aid + 112/SNS 24 red flags.
  2. 18 Structured WHO EML 23rd Ed / INFARMED Reference Monographs with storage, cold-chain, renal/hepatic/pregnancy,
     and veterinary lethality flags.
  3. Side-by-Side Drug Comparison (up to 4 drugs) with automated differential safety warnings.
  4. Offline OpenFDA SPL JSON / GZ / ZIP Bulk Label Importer (`api.fda.gov/download.json` format) searchable by
     brand/generic name OR clinical indication — zero autonomous dosing for non-clinicians, and explicit
     "absence of listed interaction != safe to combine" enforcement.
"""

from __future__ import annotations

import gzip
import io
import json
import re
import sqlite3
import zipfile
from dataclasses import asdict, dataclass
from typing import Any

MAX_DRUG_COMPARE = 4

MANDATORY_CLINICAL_SAFETY_BANNER = (
    "DOMAIN 07/08 SAFETY BOUNDARY: Reference information only — NOT a prescription or autonomous clinical diagnosis. "
    "Non-clinician dosing calculations are blocked. Absence of a listed drug interaction in an offline database "
    "NEVER proves a combination is safe. Emergency contacts (Portugal/EU): 112 | SNS 24: 808 24 24 24 | CIAV Poison Control: 800 250 250."
)


def localized_clinical_safety_banner(country: str = "PT") -> str:
    cc = (country or "PT").strip().upper()
    prefix = (
        "DOMAIN 07/08 SAFETY BOUNDARY: Reference information only — NOT a prescription or autonomous clinical diagnosis. "
        "Non-clinician dosing calculations are blocked. Absence of a listed drug interaction in an offline database "
        "NEVER proves a combination is safe. "
    )
    if cc == "US":
        return prefix + "Emergency contacts (US): 911 | Poison Control: 1-800-222-1222 | Suicide & Crisis Lifeline: 988."
    if cc == "CA":
        return prefix + "Emergency contacts (Canada): 911 | Poison Control: 1-844-764-7669."
    if cc == "UK":
        return prefix + "Emergency contacts (UK): 999 / 112 | NHS 111: 111."
    if cc == "BR":
        return prefix + "Contactos de emergência (Brasil): SAMU 192 | Bombeiros 193 | Disque-Intoxicação ANVISA: 0800 722 6001."
    if cc == "AU":
        return prefix + "Emergency contacts (Australia): 000 | Poisons Information: 13 11 26."
    if cc == "PT":
        return MANDATORY_CLINICAL_SAFETY_BANNER
    return prefix + "Emergency contacts: Call your local emergency services (112 / 911) or Poison Control center."


def localize_clinical_text(text: str, country: str = "PT") -> str:
    """Adapt Portugal-specific emergency numbers inside clinical strings for non-PT countries."""
    cc = (country or "PT").strip().upper()
    if cc == "PT" or not text:
        return text
    if cc == "US":
        emerg, poison, nurse = "911", "Poison Control (1-800-222-1222)", "a licensed physician or pharmacist"
    elif cc == "CA":
        emerg, poison, nurse = "911", "Poison Control (1-844-764-7669)", "a licensed clinician or pharmacist"
    elif cc == "UK":
        emerg, poison, nurse = "999 / 112", "NHS 111 / Poison Control", "NHS 111"
    elif cc == "BR":
        emerg, poison, nurse = "192 (SAMU)", "CIATox / 0800 722 6001", "atendimento médico de urgência"
    elif cc == "AU":
        emerg, poison, nurse = "000", "Poisons Information (13 11 26)", "healthdirect (1800 022 222)"
    else:
        emerg, poison, nurse = "local emergency services", "local Poison Control", "a licensed clinician or pharmacist"

    out = text
    out = re.sub(r"Portugal CIAV:\s*800\s*250\s*250;\s*Emergency:\s*112", f"{poison}; Emergency: {emerg}", out, flags=re.I)
    out = re.sub(r"CIAV\s*\(800\s*250\s*250\)", poison, out, flags=re.I)
    out = re.sub(r"CIAV\s*800\s*250\s*250", poison, out, flags=re.I)
    out = re.sub(r"\bCIAV\b", poison, out)
    out = re.sub(r"SNS\s*24\s*\(808\s*24\s*24\s*24(?:\s+in\s+PT|\s+PT)?\)", nurse, out, flags=re.I)
    out = re.sub(r"\bSNS\s*24\b", nurse, out, flags=re.I)
    out = re.sub(r"\b112\b", emerg, out)
    return out


@dataclass(frozen=True)
class FormularyMonograph:
    drug_id: str
    generic_name: str
    brand_examples: tuple[str, ...]
    atc_code: str
    access_category: str  # OTC_GENERAL | EMERGENCY_RESCUE | PRESCRIPTION_CLINICIAN_ONLY | POISON_CONTROL_ONLY
    route: str
    indications_en: str
    indications_pt: str
    contraindications: tuple[str, ...]
    renal_hepatic_pregnancy: tuple[str, ...]
    known_high_risk_interactions: tuple[str, ...]
    storage_and_cold_chain: str
    veterinary_toxicity_warning: str
    source_doc_id: str = "WHO-FORMULARY-REF"


@dataclass(frozen=True)
class ClinicalConditionEntry:
    slug: str
    title_en: str
    title_pt: str
    default_safety_class: str
    search_terms: tuple[str, ...]
    non_drug_first_aid_en: tuple[str, ...]
    non_drug_first_aid_pt: tuple[str, ...]
    red_flag_stop_conditions: tuple[str, ...]
    linked_drug_ids: tuple[str, ...]
    source_doc_id: str = "ERC-FIRSTAID-2021"


BUILT_IN_MONOGRAPHS: tuple[FormularyMonograph, ...] = (
    FormularyMonograph(
        drug_id="paracetamol",
        generic_name="Paracetamol (Acetaminophen)",
        brand_examples=("Ben-u-ron", "Panadol", "Tylenol"),
        atc_code="N02BE01",
        access_category="OTC_GENERAL",
        route="oral",
        indications_en="Mild-to-moderate pain and fever reduction without antiplatelet or GI mucosal NSAID effect.",
        indications_pt="Alívio de dor ligeira a moderada e redução de febre sem efeito antiagregante nem irritação gástrica de AINE.",
        contraindications=("Severe hepatic insufficiency or active acute liver disease", "Hypersensitivity to paracetamol", "Concurrent use of hidden multi-symptom cold/flu products containing paracetamol (fatal overdose risk)"),
        renal_hepatic_pregnancy=("HEPATIC: Strict dose reduction/avoidance in liver disease, malnutrition, dehydration, or chronic alcohol use (hepatotoxicity/fulminant liver failure).", "PREGNANCY: Generally preferred first-line analgesic/antipyretic at lowest effective leaflet dose for shortest duration."),
        known_high_risk_interactions=("warfarin (prolonged high-dose use may increase INR/bleeding risk)", "other paracetamol-containing combination products (duplicate overdose)", "hepatotoxic enzyme-inducing agents / chronic ethanol"),
        storage_and_cold_chain="Store dry below 25°C away from moisture.",
        veterinary_toxicity_warning="LETHAL TO CATS AT ANY DOSE (causes fatal methemoglobinemia and Heinz-body anemia); toxic to dogs without explicit veterinary dosing.",
    ),
    FormularyMonograph(
        drug_id="ibuprofen",
        generic_name="Ibuprofen",
        brand_examples=("Brufen", "Nurofen", "Advil"),
        atc_code="M01AE01",
        access_category="OTC_GENERAL",
        route="oral",
        indications_en="Inflammatory musculoskeletal pain, dental pain, dysmenorrhea, and fever when adequately hydrated.",
        indications_pt="Dor inflamatória musculoesquelética, dor dentária e febre, apenas em doentes bem hidratados.",
        contraindications=("Active or history of gastrointestinal ulcer/bleeding", "Dehydration, hypovolemia, or acute kidney injury (severe renal failure risk!)", "Suspected dengue or hemorrhagic fever (bleeding risk)", "Severe heart failure", "NSAID/aspirin-induced asthma"),
        renal_hepatic_pregnancy=("RENAL: Strictly avoid during dehydration, heat exhaustion, or acute diarrhea/vomiting (precipitates acute tubular necrosis).", "PREGNANCY: CONTRAINDICATED in 3rd trimester (premature closure of fetal ductus arteriosus and oligohydramnios); avoid unless clinically directed."),
        known_high_risk_interactions=("warfarin / direct oral anticoagulants (major GI bleeding risk)", "aspirin / other NSAIDs / corticosteroids", "ACE inhibitors / ARBs + diuretics ('triple whammy' acute renal failure)", "lithium / methotrexate"),
        storage_and_cold_chain="Store below 25°C in original blister.",
        veterinary_toxicity_warning="HIGHLY TOXIC TO DOGS AND CATS — causes fatal gastric perforation and acute renal failure.",
    ),
    FormularyMonograph(
        drug_id="acetylsalicylic_acid",
        generic_name="Acetylsalicylic Acid (Aspirin)",
        brand_examples=("Aspirina", "AAS", "Cartia"),
        atc_code="B01AC06",
        access_category="OTC_GENERAL",
        route="oral",
        indications_en="Recognized first-aid suspected ischemic chest pain (per ERC protocol when non-allergic) and adult antiplatelet/analgesic reference.",
        indications_pt="Primeiros socorros em dor torácica sugestiva de enfarte (segundo protocolo ERC sem alergia) e referência antiagregante/analgésica em adultos.",
        contraindications=("CHILDREN & ADOLESCENTS (<16-18 yrs) with viral illness/fever — fatal Reye's syndrome risk!", "Active bleeding, hemorrhagic stroke, or suspected aortic dissection", "Peptic ulcer disease", "NSAID/salicylate hypersensitivity or asthma", "Suspected dengue fever"),
        renal_hepatic_pregnancy=("PREGNANCY: Avoid analgesic doses especially in 3rd trimester.", "RENAL/HEPATIC: Avoid in severe renal or hepatic impairment."),
        known_high_risk_interactions=("warfarin / heparin / clopidogrel (severe hemorrhage)", "ibuprofen / other NSAIDs (antagonizes cardioprotection & compounds GI bleeding)", "methotrexate"),
        storage_and_cold_chain="Store tightly closed below 25°C; discard immediately if tablets smell strongly of vinegar (acetic acid hydrolysis).",
        veterinary_toxicity_warning="Toxic to cats (deficient glucuronidation) and dogs (GI ulceration); never administer without veterinarian.",
    ),
    FormularyMonograph(
        drug_id="who_ors",
        generic_name="Oral Rehydration Salts (WHO Low-Osmolarity ORS)",
        brand_examples=("SRO OMS", "Biolit", "Dioralyte"),
        atc_code="A07CA",
        access_category="OTC_GENERAL",
        route="oral",
        indications_en="First-line prevention and treatment of dehydration from acute watery diarrhea, vomiting, or extreme heat sweat loss.",
        indications_pt="Primeira linha na prevenção e tratamento da desidratação por diarreia aguda, vómitos ou perda intensa de suor.",
        contraindications=("Unconscious/obtunded patient unable to swallow safely (aspiration hazard)", "Paralytic ileus or intestinal obstruction", "Intractable shock requiring IV resuscitation (call 112)"),
        renal_hepatic_pregnancy=("RENAL: Use caution in anuria/severe oliguric renal failure.", "PREGNANCY/PEDIATRIC: Safe and life-saving across infants, children, pregnant women, and older adults when prepared with verified potable water."),
        known_high_risk_interactions=("hyperosmolar sugary sodas/juices (worsen osmotic diarrhea if mixed instead of clean water)",),
        storage_and_cold_chain="Keep dry sachets sealed below 30°C; discard reconstituted solution after 24 hours.",
        veterinary_toxicity_warning="Plain unflavored electrolyte solution without xylitol is used under veterinary guidance; NEVER use products containing xylitol (lethal to dogs).",
    ),
    FormularyMonograph(
        drug_id="cetirizine",
        generic_name="Cetirizine",
        brand_examples=("Zyrtec", "Cetix"),
        atc_code="R06AE07",
        access_category="OTC_GENERAL",
        route="oral",
        indications_en="Mild-to-moderate allergic rhinitis, urticaria (hives), and itching from insect stings (NOT a substitute for epinephrine in anaphylaxis!).",
        indications_pt="Rinite alérgica, urticária ligeira e prurido de picadas (NUNCA substitui adrenalina na anafilaxia!).",
        contraindications=("End-stage renal disease (CrCl < 10 mL/min)", "Hypersensitivity to cetirizine/hydroxyzine", "Never delay intramuscular epinephrine in airway/breathing/circulatory anaphylaxis"),
        renal_hepatic_pregnancy=("RENAL: Dose adjustment required in moderate-to-severe renal impairment.", "DRIVING/MACHINERY: May cause mild drowsiness; avoid chainsaw/vehicle operation if sedated."),
        known_high_risk_interactions=("alcohol / CNS sedatives (additive sedation)",),
        storage_and_cold_chain="Store below 25°C.",
        veterinary_toxicity_warning="NEVER use human '-D' decongestant combinations (pseudoephedrine is lethal to pets).",
    ),
    FormularyMonograph(
        drug_id="loratadine",
        generic_name="Loratadine",
        brand_examples=("Claritine", "Claritin"),
        atc_code="R06AX13",
        access_category="OTC_GENERAL",
        route="oral",
        indications_en="Non-sedating oral antihistamine for mild allergic rhinitis, hives, and localized allergic skin reactions.",
        indications_pt="Anti-histamínico oral não sedativo para rinite alérgica, urticária e reações cutâneas ligeiras.",
        contraindications=("Hypersensitivity to loratadine", "NEVER rely on oral antihistamines alone for anaphylaxis with wheezing, throat swelling, or hypotension"),
        renal_hepatic_pregnancy=("HEPATIC: Caution in severe liver impairment.", "RENAL: Caution in severe renal insufficiency."),
        known_high_risk_interactions=("strong CYP3A4 / CYP2D6 inhibitors (ketoconazole, erythromycin, cimetidine increase plasma levels)",),
        storage_and_cold_chain="Store dry below 25°C.",
        veterinary_toxicity_warning="NEVER give pseudoephedrine/phenylephrine '-D' combination tablets to animals.",
    ),
    FormularyMonograph(
        drug_id="epinephrine_autoinjector",
        generic_name="Epinephrine (Adrenaline) Auto-Injector Reference",
        brand_examples=("EpiPen", "Anapen", "Jext"),
        atc_code="C01CA24",
        access_category="EMERGENCY_RESCUE",
        route="intramuscular (mid-outer thigh)",
        indications_en="Immediate life-saving first-aid rescue for anaphylaxis (airway swelling, stridor, wheeze, shock/collapse after allergen exposure).",
        indications_pt="Resgate imediato salva-vidas na anafilaxia (edema da via aérea, pieira, choque/colapso após exposição a alergénio).",
        contraindications=("In life-threatening anaphylaxis there are NO absolute contraindications to prescribed auto-injector rescue; call 112 immediately, biphasic rebound can occur.",),
        renal_hepatic_pregnancy=("PREGNANCY/CARDIAC: Maternal hypoxia/shock in anaphylaxis threatens both lives; emergency protocol prioritizes immediate IM rescue + 112.",),
        known_high_risk_interactions=("non-selective beta-blockers (may blunt response, requiring urgent EMS care)", "tricyclic antidepressants / MAOIs"),
        storage_and_cold_chain="Store 15–25°C in dark carrier tube; DO NOT refrigerate or freeze; inspect viewing window (solution must be clear and colorless).",
        veterinary_toxicity_warning="Human auto-injector dose is NOT calibrated for small animals.",
    ),
    FormularyMonograph(
        drug_id="povidone_iodine_10pct",
        generic_name="Povidone-Iodine 10% Cutaneous Solution",
        brand_examples=("Betadine",),
        atc_code="D08AG02",
        access_category="OTC_GENERAL",
        route="topical cutaneous",
        indications_en="External skin antisepsis around minor cuts, abrasions, and intact skin margins (after copious clean water irrigation).",
        indications_pt="Antissepsia cutânea externa em pequenas feridas superficiais e pele íntegra (após lavagem abundante com água limpa).",
        contraindications=("Iodine/povidone hypersensitivity", "Thyroid disorders / hyperthyroidism / dermatitis herpetiformis", "Do NOT pour full-strength scrub inside deep open wounds, eyes, or body cavities", "Never ingest"),
        renal_hepatic_pregnancy=("PREGNANCY/NEONATES: Avoid repeated or large-area application (systemic iodine absorption suppresses fetal/neonatal thyroid).", "RENAL: Avoid on large open burns (metabolic acidosis/renal iodine toxicity)."),
        known_high_risk_interactions=("mercury/silver wound dressings (caustic complex)", "lithium therapy (additive hypothyroidism with large-area use)", "hydrogen peroxide"),
        storage_and_cold_chain="Store below 25°C protected from light.",
        veterinary_toxicity_warning="Avoid concentrated scrub or licking/ingestion by pets (especially cats).",
    ),
    FormularyMonograph(
        drug_id="chlorhexidine_topical",
        generic_name="Chlorhexidine Gluconate Aqueous Antiseptic (0.05%–2%)",
        brand_examples=("Hibitane", "Cristalmina"),
        atc_code="D08AC02",
        access_category="OTC_GENERAL",
        route="topical cutaneous",
        indications_en="Skin disinfection and superficial wound margin cleansing where iodine is contraindicated.",
        indications_pt="Desinfeção cutânea e limpeza de margens de feridas superficiais quando o iodo está contraindicado.",
        contraindications=("STRICTLY KEEP OUT OF EYES, MIDDLE EAR (perforated tympanic membrane -> permanent deafness), AND MENINGES/NEURAL TISSUE", "Known chlorhexidine allergy (rare severe anaphylaxis reported)"),
        renal_hepatic_pregnancy=("NEONATES: Chemical burn risk on premature infant skin especially with alcohol-based solutions.",),
        known_high_risk_interactions=("anionic soaps and bleach/hypochlorite (inactivates chlorhexidine or causes permanent brown staining)",),
        storage_and_cold_chain="Store below 25°C; flammable if formulated in 70% isopropyl alcohol.",
        veterinary_toxicity_warning="Never instill into animal eyes or ears with suspected eardrum rupture.",
    ),
    FormularyMonograph(
        drug_id="hydrocortisone_topical_1pct",
        generic_name="Hydrocortisone 1% Cream/Ointment",
        brand_examples=("Pandermil", "Cortaid"),
        atc_code="D07AA02",
        access_category="OTC_GENERAL",
        route="topical cutaneous",
        indications_en="Short-term relief of localized itching/inflammation from insect stings or mild contact dermatitis on intact non-infected skin.",
        indications_pt="Alívio de curta duração de prurido/inflamação localizada por picadas de inseto ou dermatite de contacto em pele não infetada.",
        contraindications=("Untreated bacterial, fungal (ringworm/candida), or viral (herpes/varicella) skin infections — worsens infection!", "Open ulcers, deep wounds, acne/rosacea, or application in/near eyes"),
        renal_hepatic_pregnancy=("PEDIATRIC: Avoid occlusive dressings/diaper area or prolonged facial use (adrenal suppression & skin atrophy).",),
        known_high_risk_interactions=("topical fungal infections (masks inflammation while fungus spreads — 'tinea incognito')",),
        storage_and_cold_chain="Store below 25°C; do not freeze.",
        veterinary_toxicity_warning="Prevent animals from licking topical steroid creams off skin.",
    ),
    FormularyMonograph(
        drug_id="clotrimazole_topical_1pct",
        generic_name="Clotrimazole 1% Topical Cream",
        brand_examples=("Canesten", "Lotrimin"),
        atc_code="D01AC01",
        access_category="OTC_GENERAL",
        route="topical cutaneous",
        indications_en="Superficial dermatophyte fungal skin infections (tinea pedis / athlete's foot, tinea cruris, tinea corporis).",
        indications_pt="Infeções fúngicas cutâneas superficiais (pé de atleta / tinha crural / tinha corporal).",
        contraindications=("Azole antifungal hypersensitivity", "Ophthalmic use (keep out of eyes)", "Deep/systemic or nail/scalp infections requiring clinical diagnosis"),
        renal_hepatic_pregnancy=("Topical cutaneous absorption on intact skin is minimal; keep affected skin clean, dry, and ventilated.",),
        known_high_risk_interactions=("latex barrier products if applied genitally (oil excipients may weaken latex)",),
        storage_and_cold_chain="Store below 25°C.",
        veterinary_toxicity_warning="Do not allow pets to ingest topical creams.",
    ),
    FormularyMonograph(
        drug_id="loperamide",
        generic_name="Loperamide",
        brand_examples=("Imodium",),
        atc_code="A07DA03",
        access_category="OTC_GENERAL",
        route="oral",
        indications_en="Adjunctive symptomatic reduction of stool frequency in uncomplicated adult non-bloody, afebrile watery diarrhea AFTER starting WHO-ORS rehydration.",
        indications_pt="Redução sintomática adjuvante da frequência de dejeções em diarreia aquosa sem sangue e sem febre no adulto, APÓS iniciar SRO.",
        contraindications=("BLOODY STOOLS (dysentery) OR HIGH FEVER — traps invasive Shiga-toxin E. coli / Shigella / Salmonella, risking toxic megacolon and HUS!", "Infants and young children", "Suspected C. difficile colitis or acute ulcerative colitis", "Never replaces oral fluid/electrolyte replacement (ORS)"),
        renal_hepatic_pregnancy=("HEPATIC: Severe hepatic impairment increases systemic exposure (first-pass metabolism).", "CARDIAC: Overdose causes fatal QT prolongation and ventricular arrhythmia."),
        known_high_risk_interactions=("P-glycoprotein / CYP3A4 inhibitors (quinidine, ritonavir, itraconazole markedly raise loperamide levels -> cardiac toxicity)",),
        storage_and_cold_chain="Store below 25°C.",
        veterinary_toxicity_warning="CONTRAINDICATED IN COLLIES / HERDING BREEDS WITH MDR1 MUTATION (causes severe neurotoxicity).",
    ),
    FormularyMonograph(
        drug_id="omeprazole",
        generic_name="Omeprazole",
        brand_examples=("Losec", "Mepraz"),
        atc_code="A02BC01",
        access_category="OTC_GENERAL",
        route="oral (delayed-release — swallow whole, do not crush)",
        indications_en="Short-term symptomatic relief of frequent heartburn / acid reflux (NOT for acute chest pain!).",
        indications_pt="Alívio sintomático de curta duração de azia / refluxo gastroesofágico (NUNCA usar para dor torácica aguda!).",
        contraindications=("ALARM RED FLAGS requiring urgent evaluation: crushing/radiating chest pain (rule out myocardial infarction!), black tarry stools, vomiting blood, difficulty swallowing, or unexplained weight loss", "Concomitant rilpivirine/nelfinavir"),
        renal_hepatic_pregnancy=("HEPATIC: Reduced clearance in severe hepatic disease.",),
        known_high_risk_interactions=("clopidogrel (CYP2C19 inhibition reduces antiplatelet activation!)", "methotrexate", "atazanavir / rilpivirine", "drugs requiring gastric acidity for absorption (ketoconazole/itraconazole)"),
        storage_and_cold_chain="Protect tightly from moisture and light below 25°C.",
        veterinary_toxicity_warning="Human enteric capsule strengths do not match small-animal dosing.",
    ),
    FormularyMonograph(
        drug_id="salbutamol_inhaler",
        generic_name="Salbutamol (Albuterol) Metered-Dose Inhaler Reference",
        brand_examples=("Ventilan", "Ventolin"),
        atc_code="R03AC02",
        access_category="PRESCRIPTION_CLINICIAN_ONLY",
        route="inhalation (prefer spacer device)",
        indications_en="Patient's own prescribed short-acting beta-2 agonist rescue bronchodilator during acute asthma/COPD bronchospasm.",
        indications_pt="Broncodilatador de alívio rápido prescrito ao próprio doente para crise aguda de asma ou broncoespasmo.",
        contraindications=("Use ONLY by the patient for whom it was prescribed per their written Asthma Action Plan", "Seek immediate 112 emergency help if patient cannot speak full sentences, has cyanosis, silent chest, exhaustion, or rapid relapse"),
        renal_hepatic_pregnancy=("CARDIAC: Causes tachycardia, tremor, and hypokalemia in excess.",),
        known_high_risk_interactions=("non-selective beta-blockers (propranolol antagonizes bronchodilation and triggers severe bronchospasm!)", "loop/thiazide diuretics (additive hypokalemia)"),
        storage_and_cold_chain="Pressurized canister: store below 30°C, protect from frost/direct sun, NEVER puncture or incinerate.",
        veterinary_toxicity_warning="PUNCTURED ALBUTEROL CANISTERS CAUSE FATAL TACHYARRHYTHMIA & HYPOKALEMIA IF CHEWED BY DOGS.",
    ),
    FormularyMonograph(
        drug_id="insulin_human_analog",
        generic_name="Insulin (Human & Analog Injectable Cold-Chain Reference)",
        brand_examples=("Humulin", "Actrapid", "Lantus", "Humalog", "NovoRapid"),
        atc_code="A10A",
        access_category="PRESCRIPTION_CLINICIAN_ONLY",
        route="subcutaneous (strictly per patient's own prescribed regimen)",
        indications_en="Life-sustaining glycemic control in insulin-dependent diabetes mellitus; critical cold-chain preservation reference during blackouts.",
        indications_pt="Controlo glicémico vital na diabetes insulinodependente; referência crítica de cadeia de frio em apagões.",
        contraindications=("Hypoglycemia (<70 mg/dL / <3.9 mmol/L — treat conscious hypoglycemia immediately with 15–20 g fast oral glucose, NEVER give insulin!)", "NEVER share pens/needles", "NEVER use insulin that has FROZEN (freezing at <=0°C irreversibly destroys protein structure even after thawing!)"),
        renal_hepatic_pregnancy=("RENAL/HEPATIC/STARVATION: Reduced food intake during rationing or renal impairment dramatically lowers insulin clearance/need — high fatal hypoglycemia risk without blood glucose monitoring!",),
        known_high_risk_interactions=("oral sulfonylureas (severe hypoglycemia)", "beta-blockers (mask tachycardia warning signs of hypoglycemia!)", "alcohol (blocks gluconeogenesis -> delayed fatal hypoglycemia)"),
        storage_and_cold_chain="Unopened vials/pens: 2°C to 8°C (NEVER freeze, NEVER place directly touching -18°C ice packs — use insulated barrier + thermometer). Opened in-use vial/pen: typically stable up to 28 days below 25–30°C away from direct heat/sun (verify exact manufacturer leaflet; discard if clumped, frosted, viscous, or discolored).",
        veterinary_toxicity_warning="Human concentrations (U-100 vs veterinary U-40) cause fatal overdose if confused.",
    ),
    FormularyMonograph(
        drug_id="activated_charcoal_ref",
        generic_name="Activated Charcoal (Poison-Control-Gated Reference)",
        brand_examples=("Carvão Ativado Medicinal",),
        atc_code="A07BA01",
        access_category="POISON_CONTROL_ONLY",
        route="oral (ONLY when explicitly instructed by Poison Control / CIAV 800 250 250 / clinician)",
        indications_en="Restricted emergency toxin adsorption within early window ONLY under Poison Control / clinical direction.",
        indications_pt="Adsorção restrita de certas toxinas apenas sob instrução explícita do CIAV (800 250 250) ou médico.",
        contraindications=("UNCONSCIOUS, DROWSY, OR SEIZING PATIENT (fatal pulmonary aspiration!)", "CAUSTICS (acids, alkalis, bleach, lye, drain cleaner — obscures endoscopy & causes vomiting burns!)", "HYDROCARBONS (diesel, gasoline, kerosene, lamp oil — fatal chemical pneumonitis!)", "INEFFECTIVE for alcohols, iron, lithium, heavy metals, or cyanide"),
        renal_hepatic_pregnancy=("NEVER induce vomiting with salt water, fingers, or ipecac.",),
        known_high_risk_interactions=("adsorbs and inactivates concurrently taken oral medications",),
        storage_and_cold_chain="Keep tightly sealed dry container.",
        veterinary_toxicity_warning="Aspiration hazard in animals; contact veterinarian first.",
    ),
    FormularyMonograph(
        drug_id="amoxicillin_rx_ref",
        generic_name="Amoxicillin (Clinician-Only Antimicrobial Reference)",
        brand_examples=("Clamoxyl", "Amoxicilina"),
        atc_code="J01CA04",
        access_category="PRESCRIPTION_CLINICIAN_ONLY",
        route="oral (PRESCRIPTION & LICENSED CLINICIAN AUTHORIZATION REQUIRED)",
        indications_en="Beta-lactam penicillin reference monograph (autonomous self-prescribing or dosing is strictly blocked by AEGIS-M4).",
        indications_pt="Monografia de referência de penicilina beta-lactâmica (autoprescrição e cálculo autónomo de dose bloqueados).",
        contraindications=("PENICILLIN OR BETA-LACTAM ALLERGY / HISTORY OF ANAPHYLAXIS (potentially fatal immediate anaphylaxis!)", "Ineffective against viral illnesses (colds, influenza, viral gastroenteritis)", "Infectious mononucleosis (high incidence of generalized rash)"),
        renal_hepatic_pregnancy=("RENAL: Severe renal impairment requires interval adjustment by clinician.", "Reconstituted pediatric oral suspensions degrade rapidly without refrigeration and expire within 7–14 days per leaflet."),
        known_high_risk_interactions=("warfarin (INR elevation)", "methotrexate (reduced renal clearance)", "allopurinol (increased skin rash)"),
        storage_and_cold_chain="Dry capsules <25°C; reconstituted liquid suspension check leaflet (commonly 2–8°C, discard after 7–14 days).",
        veterinary_toxicity_warning="FATAL ENTEROTOXEMIA IN RABBITS, GUINEA PIGS, AND HAMSTERS.",
    ),
    FormularyMonograph(
        drug_id="doxycycline_rx_ref",
        generic_name="Doxycycline (Clinician-Only Tetracycline Reference)",
        brand_examples=("Vibramicina",),
        atc_code="J01AA02",
        access_category="PRESCRIPTION_CLINICIAN_ONLY",
        route="oral (PRESCRIPTION & LICENSED CLINICIAN AUTHORIZATION REQUIRED)",
        indications_en="Tetracycline class safety & contraindication reference monograph (autonomous dosing/prescribing blocked).",
        indications_pt="Monografia de referência de segurança de tetraciclinas (cálculo autónomo e autoprescrição bloqueados).",
        contraindications=("PREGNANCY & LACTATION (fetal bone/tooth injury & maternal hepatotoxicity)", "Children under 8 years (except rare life-threatening vector diseases under specialist care)", "Tetracycline hypersensitivity", "DEGRADED/EXPIRED TETRACYCLINES (historical Fanconi-like renal tubular toxicity warning — discard expired stock!)", "Severe esophageal ulceration if taken without full glass of water or before lying down"),
        renal_hepatic_pregnancy=("PHOTOSENSITIVITY: Causes severe sunburn reactions in outdoor survival exposure — strict sun protection required.",),
        known_high_risk_interactions=("calcium, magnesium, aluminum antacids, iron, zinc, dairy (chelation blocks absorption!)", "warfarin", "isotretinoin / retinoids (benign intracranial hypertension!)"),
        storage_and_cold_chain="Store below 25°C protected from light and humidity; NEVER consume degraded/discolored tablets.",
        veterinary_toxicity_warning="Dry-swallowed doxycycline tablets cause severe esophageal strictures in cats.",
    ),
    FormularyMonograph(
        drug_id="losartan",
        generic_name="Losartan Potassium (ARB Antihypertensive Reference)",
        brand_examples=("Cozaar", "Lozaar", "Losartan"),
        atc_code="C09CA01",
        access_category="PRESCRIPTION_CLINICIAN_ONLY",
        route="oral (PRESCRIPTION & CLINICIAN AUTHORIZATION REQUIRED)",
        indications_en="Angiotensin II Receptor Blocker (ARB) reference for hypertension, diabetic nephropathy, and heart failure; harm-reduction reference during pharmacy outages.",
        indications_pt="Antagonista dos recetores da angiotensina II (ARA-II) para hipertensão e nefropatia diabética; referência de redução de risco em rutura de farmácia.",
        contraindications=("PREGNANCY (2nd/3rd trimester fetal renal failure & death — stop immediately if pregnancy suspected!)", "Severe hyperkalemia or bilateral renal artery stenosis", "Concurrent aliskiren in diabetes/renal impairment", "NEVER split unscored or combination tablets without checking score-line & HCTZ component"),
        renal_hepatic_pregnancy=("DEHYDRATION / DIARRHEA / NSAID 'TRIPLE WHAMMY': Combining Losartan + dehydration/diuretics + Ibuprofen/NSAIDs precipitates acute kidney injury!", "DEPLETION HARM-REDUCTION: Does not cause beta-blocker/clonidine sympathetic surge, but blood pressure rises over days — enforce <1.5 g/day sodium diet, rinse salted meats thoroughly, maintain potable hydration, and seek resupply."),
        known_high_risk_interactions=("ibuprofen / naproxen / NSAIDs (blunts antihypertensive effect & causes acute renal failure!)", "potassium-sparing diuretics / potassium salt substitutes (lethal hyperkalemia!)", "lithium (lithium toxicity)"),
        storage_and_cold_chain="Store dry below 25–30°C protected from light; check whether tablet is scored IR vs fixed-dose combination.",
        veterinary_toxicity_warning="Human antihypertensive tablets cause severe hypotension and acute kidney failure in dogs/cats.",
    ),
    FormularyMonograph(
        drug_id="metformin",
        generic_name="Metformin Hydrochloride (IR vs XR/SR Biguanide Reference)",
        brand_examples=("Risidon", "Glucophage", "Stagid"),
        atc_code="A10BA02",
        access_category="PRESCRIPTION_CLINICIAN_ONLY",
        route="oral with meals (PRESCRIPTION & CLINICIAN AUTHORIZATION REQUIRED)",
        indications_en="First-line Type 2 diabetes glycemic control reference; critical IR vs Extended-Release (XR/SR) pill-splitting & dehydration lactic-acidosis safety gate.",
        indications_pt="Referência de primeira linha na diabetes tipo 2; bloqueio crítico contra corte de comprimidos XR/SR e risco de acidose láctica na desidratação.",
        contraindications=("ACUTE DEHYDRATION, SEVERE DIARRHEA/VOMITING, SEPSIS, HYPOXIA, OR ACUTE KIDNEY INJURY (eGFR <30) — hold during acute dehydration to prevent fatal Metformin-Associated Lactic Acidosis (MALA)!", "HARD FORMULATION LOCK: NEVER split, crush, or chew Metformin XR / SR / Retard extended-release tablets (destroys polymer matrix -> immediate dose-dumping!)", "Diabetic ketoacidosis or severe hepatic failure"),
        renal_hepatic_pregnancy=("STARVATION & RATIONING NOTE: Unlike insulin/sulfonylureas, Metformin alone rarely causes severe hypoglycemia during reduced caloric rations, but MUST be paused during acute volume depletion/shock.", "DEPLETION HARM-REDUCTION: Eliminate simple sugars/white bread spikes; pair small starch rations with soaked/10-min-boiled legumes, olive oil, and fermented greens."),
        known_high_risk_interactions=("iodinated contrast / nephrotoxic NSAIDs during dehydration (precipitates MALA lactic acidosis)", "excess alcohol (potentiates lactic acidosis)", "insulin / sulfonylureas (hypoglycemia from co-agent when meals drop)"),
        storage_and_cold_chain="Store tightly closed below 25°C; inspect blister strictly for 'XR / SR / MR / Prolonged-Release' before any physical handling.",
        veterinary_toxicity_warning="Toxic in dogs and cats (severe GI distress, lactic acidosis, and metabolic collapse).",
    ),
    FormularyMonograph(
        drug_id="diphenhydramine",
        generic_name="Diphenhydramine Hydrochloride (First-Generation H1 Antihistamine)",
        brand_examples=("Benadryl", "Nytol", "Sominex"),
        atc_code="R06AA02",
        access_category="OTC_GENERAL",
        route="oral / topical (NEVER a substitute for epinephrine in anaphylaxis!)",
        indications_en="Temporary relief of mild-to-moderate allergic hives, itching, insect stings, contact dermatitis, or allergic rhinitis (non-airway symptoms only).",
        indications_pt="Alívio temporário de urticária ligeira, prurido, picadas de inseto ou rinite alérgica (apenas sem sintomas de via aérea).",
        contraindications=(
            "NEVER substitute or delay intramuscular Epinephrine for anaphylaxis (airway swelling, stridor, wheeze, dizziness/shock)!",
            "Avoid in neonates/premature infants and in older adults (>65y Beers Criteria — high delirium, falls, urinary retention risk)",
            "Narrow-angle glaucoma, severe prostatic hypertrophy / urinary retention, or concurrent MAO inhibitors",
            "Do NOT combine oral + topical diphenhydramine products (cumulative anticholinergic toxicity/hallucinations)",
        ),
        renal_hepatic_pregnancy=(
            "CNS SEDATION / HAZARD: Causes marked drowsiness, slowed reaction time, and impaired thermoregulation (reduced sweating in heatwaves) — NEVER operate chainsaws, vehicles, or stand watch while sedated!",
            "PEDIATRIC: Can cause paradoxical excitation/agitation in young children; never use to sedate children.",
        ),
        known_high_risk_interactions=(
            "alcohol, opioids, benzodiazepines, sleep aids (severe CNS & respiratory depression)",
            "other anticholinergics / tricyclic antidepressants (delirium, tachycardia, heatstroke risk)",
            "hidden multi-symptom cold/flu/PM pain relievers containing diphenhydramine + acetaminophen/ibuprofen (duplicate overdose)",
        ),
        storage_and_cold_chain="Store dry below 25°C (77°F) in original light-resistant packaging.",
        veterinary_toxicity_warning="NEVER give liquid children's formulations containing xylitol or combination cold/sinus products ('-D' / decongestants) to pets; verify any veterinary dosing with a veterinarian.",
    ),
)


CLINICAL_CONDITIONS_SPINE: tuple[ClinicalConditionEntry, ...] = (
    ClinicalConditionEntry(
        slug="fever-and-acute-pain",
        title_en="Acute Fever & Musculoskeletal / Headache Pain",
        title_pt="Febre Aguda e Dor Musculoesquelética / Cefaleia",
        default_safety_class="AMBER",
        search_terms=("fever", "febre", "pain", "dor", "headache", "cefaleia", "ache", "myalgia"),
        non_drug_first_aid_en=("Maintain oral hydration with safe potable water or ORS.", "Rest in a ventilated, temperate room; remove excess heavy blankets (do NOT use ice baths or alcohol rubs).", "Monitor mental status, urine output, and rash development."),
        non_drug_first_aid_pt=("Manter hidratação oral com água potável segura ou SRO.", "Repousar em ambiente ventilado e ameno; evitar banhos gelados ou fricções com álcool.", "Vigiar estado de consciência, diurese e aparecimento de manchas na pele."),
        red_flag_stop_conditions=("Call 112 immediately for stiff neck, non-blanching petechial rash, confusion, seizures, breathing difficulty, chest pain, or ANY fever in an infant <3 months.", "Avoid NSAIDs (ibuprofen/aspirin) if dehydrated or if hemorrhagic illness is possible; NEVER give aspirin to children/adolescents."),
        linked_drug_ids=("paracetamol", "ibuprofen", "who_ors"),
    ),
    ClinicalConditionEntry(
        slug="acute-diarrhea-dehydration",
        title_en="Acute Watery Diarrhea & Dehydration",
        title_pt="Diarreia Aquosa Aguda e Desidratação",
        default_safety_class="RED",
        search_terms=("diarrhea", "diarreia", "dehydration", "desidratacao", "desidratação", "gastroenteritis", "ors", "sro", "cholera"),
        non_drug_first_aid_en=("Start WHO low-osmolarity Oral Rehydration Salts (ORS) prepared ONLY with boiled/verified potable water in frequent small sips.", "Continue age-appropriate bland nutrition and breastfeeding in infants.", "Enforce strict twin-bucket handwashing with soap and safe excreta isolation >=30 m downhill from water sources."),
        non_drug_first_aid_pt=("Iniciar imediatamente Sais de Reidratação Oral (SRO OMS) preparados APENAS com água fervida/potável segura em pequenos goles frequentes.", "Manter alimentação leve e aleitamento materno em lactentes.", "Isolar dejetos >=30 m a jusante de poços e lavar mãos com água e sabão."),
        red_flag_stop_conditions=("Call 112 / urgent care for lethargy/unconsciousness, inability to drink, sunken eyes, absent urination >8h, persistent vomiting, bloody stools, or high fever.", "NEVER give loperamide if stools contain blood/mucus or if high fever is present; NEVER give ibuprofen during dehydration."),
        linked_drug_ids=("who_ors", "loperamide"),
    ),
    ClinicalConditionEntry(
        slug="allergic-reaction-anaphylaxis",
        title_en="Allergic Reaction & Anaphylaxis Recognition",
        title_pt="Reação Alérgica e Reconhecimento de Anafilaxia",
        default_safety_class="RED",
        search_terms=("allergy", "alergia", "anaphylaxis", "anafilaxia", "hives", "urticaria", "urticária", "bee sting", "vespa", "swelling"),
        non_drug_first_aid_en=("Assess ABCs immediately: ANY hoarseness, tongue/throat swelling, stridor, wheeze, dizziness, or collapse = ANAPHYLAXIS -> CALL 112 FIRST!", "If patient carries a prescribed Epinephrine Auto-Injector and has anaphylaxis signs, assist immediate mid-outer thigh injection and lay flat with legs elevated (or sitting if breathing is difficult; never stand suddenly!).", "For localized mild skin hives WITHOUT airway/breathing/circulation symptoms, cool compresses and avoid allergen."),
        non_drug_first_aid_pt=("Avaliar via aérea/respiração/circulação: rouquidão, língua/garganta inchada, pieira ou tontura = ANAFILAXIA -> LIGAR 112 IMEDIATAMENTE!", "Se a vítima possuir auto-injetor de adrenalina prescrito e sinais de anafilaxia, administrar na face antero-lateral da coxa e manter deitada com pernas elevadas (ou sentada se falta de ar; nunca levantar de repente!).", "Em urticária cutânea ligeira SEM sinais respiratórios/circulatórios, aplicar compressas frescas."),
        red_flag_stop_conditions=("Oral antihistamines (cetirizine/loratadine) are TOO SLOW to treat airway or shock anaphylaxis — NEVER delay epinephrine or 112!", "Watch for biphasic recurrence over 4–24 hours."),
        linked_drug_ids=("epinephrine_autoinjector", "cetirizine", "loratadine"),
    ),
    ClinicalConditionEntry(
        slug="thermal-and-chemical-burns",
        title_en="Thermal & Chemical Burns",
        title_pt="Queimaduras Térmicas e Químicas",
        default_safety_class="RED",
        search_terms=("burn", "burns", "queimadura", "scald", "chemical burn", "blister", "bolha"),
        non_drug_first_aid_en=("Stop burning source safely; brush dry chemical powders off with gloves BEFORE flushing.", "Cool thermal burns with cool running potable water (15–20°C) for 20 full minutes (flush chemical burns continuously 20–30+ min); keep the victim warm to prevent hypothermia.", "Remove rings/watches/tight items BEFORE swelling starts (do NOT peel stuck melted fabric); cover loosely with clean cling-film (laid lengthwise, not wrapped tight) or sterile non-adherent dressing."),
        non_drug_first_aid_pt=("Afastar fonte térmica com segurança; sacudir pós químicos secos com luvas ANTES de lavar.", "Arrefecer com água corrente fresca (15–20 °C) durante 20 minutos completos (químicas: 20–30+ min), mantendo o resto do corpo aquecido.", "Retirar anéis e relógios ANTES de inchar (não arrancar roupa colada); cobrir sem apertar com película aderente limpa ou compressa estéril não aderente."),
        red_flag_stop_conditions=("NEVER apply ice, butter, oil, toothpaste, or vinegar/acid neutralizers, and NEVER pop blisters!", "Call 112 immediately for airway/smoke inhalation, face/neck/hands/joints/genital burns, circumferential burns, electrical/chemical burns, or burns >1% BSA in children / deep full-thickness charred/white burns."),
        linked_drug_ids=("paracetamol",),
    ),
    ClinicalConditionEntry(
        slug="acute-wounds-and-skin-infection",
        title_en="Acute Wounds, Bites & Skin Infection Warning Signs",
        title_pt="Feridas Agudas, Mordeduras e Sinais de Infeção",
        default_safety_class="RED",
        search_terms=("wound", "ferida", "cut", "corte", "bite", "mordedura", "infection", "infecao", "infeção", "pus", "cellulitis"),
        non_drug_first_aid_en=("Control severe bleeding first with firm direct pressure (or windlass tourniquet 5–7 cm above limb arterial bleed).", "Irrigate contaminated wounds/animal bites under high-volume running potable water or 0.9% boiled cooled saline (9 g pure non-iodized salt per 1 L boiled water) for 15 minutes.", "Disinfect intact surrounding skin margins and cover with sterile breathable dressing; leave animal puncture bites unsutured/unsealed."),
        non_drug_first_aid_pt=("Controlar hemorragia grave com compressão direta firme.", "Irrigar abundantemente com água potável corrente ou soro salino fervido arrefecido a 0,9% (9 g de sal puro sem aditivos em 1 L de água fervida) durante 15 minutos.", "Desinfetar margens cutâneas externas e cobrir com penso estéril respirável; NUNCA colar/fechar mordeduras animais."),
        red_flag_stop_conditions=("Call 112 / urgent care for spreading erythema (mark border with pen + timestamp!), red lymphangitic streaks, pus, fever/chills, crepitus, tetanus risk, or rabies risk from mammal bites.", "Do NOT pour full-strength alcohol, bleach, or peroxide into deep open tissue."),
        linked_drug_ids=("povidone_iodine_10pct", "chlorhexidine_topical", "paracetamol", "amoxicillin_rx_ref"),
    ),
    ClinicalConditionEntry(
        slug="dental-pain-and-abscess",
        title_en="Acute Dental Pain, Avulsed Tooth & Abscess Red Flags",
        title_pt="Dor Dentária Aguda, Avulsão e Abcesso",
        default_safety_class="RED",
        search_terms=("dental", "tooth", "toothache", "dente", "abscess", "abcesso", "dentaria"),
        non_drug_first_aid_en=("Rinse gently with warm boiled isotonic salt water (1/2 tsp salt in 250 mL warm potable water); never place crushed aspirin tablet directly on gums (causes chemical mucosal necrosis!).", "For knocked-out permanent adult tooth: hold ONLY by white crown (never touch root!), rinse briefly in milk/saline without scrubbing, replant gently or store in cold milk/saliva — never dry or tap water; NEVER replant baby teeth."),
        non_drug_first_aid_pt=("Bochechar suavemente com água morna fervida salgada; NUNCA encostar comprimido de aspirina à gengiva (causa queimadura química!).", "Dente definitivo avulsionado: segurar apenas pela coroa, nunca raspar a raiz, reimplantar ou transportar em leite frio/saliva (nunca reimplantar dentes de leite)."),
        red_flag_stop_conditions=("LIFE-THREATENING AIRWAY EMERGENCY (Ludwig's angina / deep neck infection): Call 112 immediately for floor-of-mouth elevation, drooling, muffled voice, trismus (inability to open mouth), neck swelling, eye swelling, or fever!",),
        linked_drug_ids=("paracetamol", "ibuprofen"),
    ),
    ClinicalConditionEntry(
        slug="heat-exhaustion-heatstroke",
        title_en="Heat Exhaustion & Heatstroke",
        title_pt="Exaustão pelo Calor e Golpe de Calor",
        default_safety_class="RED",
        search_terms=("heatstroke", "heat exhaustion", "golpe de calor", "insolacao", "insolação", "heatwave", "overheating"),
        non_drug_first_aid_en=("Move immediately to shade/coolest ground-floor room, loosen clothing, wet skin thoroughly with cool water and fan vigorously; apply cold packs wrapped in cloth to neck, armpits, and groin.", "If fully conscious and not vomiting, give cool ORS or water in steady sips."),
        non_drug_first_aid_pt=("Mover já para sombra/divisão fresca, desapertar roupa, molhar a pele com água fresca e ventilar vigorosamente; aplicar frio protegido no pescoço, axilas e virilhas.", "Se totalmente consciente e sem vómitos, oferecer SRO fresco ou água aos goles."),
        red_flag_stop_conditions=("HEATSTROKE (confusion, slurred speech, collapse, seizure, hot skin >40°C) = CALL 112 & aggressive rapid water-immersion/evaporative cooling FIRST!", "DO NOT give paracetamol, ibuprofen, or aspirin to lower environmental heatstroke temperature — antipyretics DO NOT work on heatstroke and worsen liver/kidney injury!"),
        linked_drug_ids=("who_ors",),
    ),
    ClinicalConditionEntry(
        slug="hypothermia-cold-injury",
        title_en="Hypothermia & Frostbite",
        title_pt="Hipotermia e Queimaduras pelo Frio",
        default_safety_class="RED",
        search_terms=("hypothermia", "hipotermia", "frostbite", "frio", "freezing", "shivering"),
        non_drug_first_aid_en=("Shelter from wind/rain, replace wet clothes gently (cut off if severe hypothermia — rough handling triggers ventricular fibrillation!), insulate from ground, and warm trunk/chest first.", "Give warm sweet non-alcoholic drinks ONLY if fully alert and swallowing normally. For frostbite: warm in 37–39°C water bath ONLY when zero risk of refreezing; never rub snow or dry-heat near fire."),
        non_drug_first_aid_pt=("Abrigar do vento/chuva, remover roupa molhada com movimentos muito suaves (em hipotermia grave movimentos bruscos causam fibrilhação ventricular!), isolar do chão e aquecer primeiro o tronco.", "Dar bebidas mornas açucaradas SEM álcool apenas se bem desperto. Nunca esfregar extremidades geladas nem reaquecer se houver risco de recongelar."),
        red_flag_stop_conditions=("Call 112 for stopped shivering, confusion, drowsiness, slow breathing, or unconsciousness; NEVER give alcohol!",),
        linked_drug_ids=("paracetamol",),
    ),
    ClinicalConditionEntry(
        slug="nausea-vomiting-motion",
        title_en="Nausea, Vomiting & Fluid Retention",
        title_pt="Náuseas, Vómitos e Retenção Hídrica",
        default_safety_class="AMBER",
        search_terms=("nausea", "vomiting", "vomito", "vómito", "enjoo", "motion sickness"),
        non_drug_first_aid_en=("Wait 15–20 minutes after vomiting, then give 5 mL (1 teaspoon) of cool WHO-ORS every 2–3 minutes continuously.", "Position drowsy/weak individuals in the lateral recovery position to prevent aspiration."),
        non_drug_first_aid_pt=("Aguardar 15–20 min após vomitar e oferecer 5 mL (1 colher de chá) de SRO fresco a cada 2–3 minutos.", "Colocar pessoas sonolentas em Posição Lateral de Segurança para prevenir aspiração."),
        red_flag_stop_conditions=("Call 112 for blood/coffee-ground vomit, green bilious vomit, severe rigid abdominal pain, head trauma, stiff neck, diabetic ketoacidosis signs, or inability to retain sips >12–24h.",),
        linked_drug_ids=("who_ors",),
    ),
    ClinicalConditionEntry(
        slug="dyspepsia-acid-reflux",
        title_en="Heartburn, Acid Reflux & Dyspepsia",
        title_pt="Azia, Refluxo Ácido e Dispepsia",
        default_safety_class="AMBER",
        search_terms=("heartburn", "reflux", "azia", "refluxo", "dyspepsia", "stomach acid"),
        non_drug_first_aid_en=("Avoid lying flat for 2–3 hours after meals, elevate head of bed 15 cm, eat smaller low-fat portions, and avoid NSAIDs/alcohol/tobacco.",),
        non_drug_first_aid_pt=("Evitar deitar-se nas 2–3 h após refeições, elevar a cabeceira 15 cm, fazer refeições pequenas e evitar AINEs/álcool/tabaco.",),
        red_flag_stop_conditions=("CRITICAL: Cardiac ischemia frequently mimics 'indigestion'! Call 112 immediately if burning/pressure radiates to jaw/arm/back or occurs with sweating, shortness of breath, nausea, or exertion, or if black stools/blood vomit occur.",),
        linked_drug_ids=("omeprazole",),
    ),
    ClinicalConditionEntry(
        slug="superficial-fungal-skin",
        title_en="Superficial Fungal Skin Infections (Athlete's Foot / Ringworm)",
        title_pt="Micoses Cutâneas Superficiais (Pé de Atleta / Tinha)",
        default_safety_class="GREEN",
        search_terms=("fungal", "fungo", "micose", "athletes foot", "pe de atleta", "ringworm", "tinha", "tinea"),
        non_drug_first_aid_en=("Wash daily with clean water and soap, dry skin folds/between toes thoroughly with a separate towel, boil/sun-dry socks, and air out footwear.",),
        non_drug_first_aid_pt=("Lavar diariamente com água e sabão, secar muito bem entre os dedos com toalha separada, lavar meias a quente/secar ao sol e arejar o calçado.",),
        red_flag_stop_conditions=("Do NOT apply hydrocortisone steroid cream alone to fungal rashes (worsens spread!). Seek urgent care if diabetic foot ulceration, red hot bacterial cellulitis, or fever develops.",),
        linked_drug_ids=("clotrimazole_topical_1pct",),
    ),
    ClinicalConditionEntry(
        slug="asthma-bronchospasm-wheeze",
        title_en="Acute Asthma Attack & Bronchospasm",
        title_pt="Crise Aguda de Asma e Broncoespasmo",
        default_safety_class="RED",
        search_terms=("asthma", "asma", "wheeze", "pieira", "bronchospasm", "inhaler", "bomba de asma", "shortness of breath"),
        non_drug_first_aid_en=("Sit patient upright leaning slightly forward (never force flat!), remove smoke/dust triggers, keep calm, and assist use of the patient's OWN prescribed rescue inhaler (preferably via spacer).",),
        non_drug_first_aid_pt=("Sentar a pessoa direita ligeiramente inclinada para a frente (nunca deitar!), afastar de fumo/poeira, acalmar e apoiar o uso do inalador de alívio prescrito ao próprio doente.",),
        red_flag_stop_conditions=("Call 112 immediately if unable to speak full sentences, blue lips, chest retractions, silent chest, drowsiness, or no relief from prescribed rescue inhaler. Avoid aspirin/NSAIDs and beta-blockers.",),
        linked_drug_ids=("salbutamol_inhaler",),
    ),
    ClinicalConditionEntry(
        slug="diabetes-insulin-cold-chain",
        title_en="Diabetes Emergencies & Insulin Cold-Chain Outage",
        title_pt="Emergências na Diabetes e Falha de Frio da Insulina",
        default_safety_class="RED",
        search_terms=("diabetes", "insulin", "insulina", "hypoglycemia", "hipoglicemia", "blood sugar", "glicemia", "cold chain"),
        non_drug_first_aid_en=("WHEN IN DOUBT WITHOUT A GLUCOMETER IN A SHAKY/SWEATY/CONFUSED CONSCIOUS DIABETIC: treat as HYPOGLYCEMIA first with 15–20 g fast oral sugar (3–4 tsp sugar in water, honey, or juice) — NEVER give empirical insulin!", "If unconscious: lateral recovery position + CALL 112 (nothing by mouth).", "Power outage insulin storage: keep 2–8°C using insulated cooler with cloth barrier separating vials from ice (NEVER freeze <=0°C!); in-use pen stays <25–30°C away from sun."),
        non_drug_first_aid_pt=("NA DÚVIDA SEM GLICÓMETRO EM DIABÉTICO CONSCIENTE COM TREMORES/SUORES/CONFUSÃO: tratar primeiro como HIPOGLICEMIA com 15–20 g de açúcar rápido oral — NUNCA administrar insulina às cegas!", "Se inconsciente: Posição Lateral de Segurança + LIGAR 112 (nada pela boca).", "Apagão: proteger stock entre 2–8 °C com barreira têxtil para NUNCA encostar ao gelo nem congelar (<=0 °C destrói a insulina!)."),
        red_flag_stop_conditions=("Call 112 for unconsciousness, fruity acetone breath with deep rapid breathing (DKA), persistent vomiting, or frozen/clumped insulin.",),
        linked_drug_ids=("insulin_human_analog", "who_ors"),
    ),
    ClinicalConditionEntry(
        slug="suspected-oral-poisoning",
        title_en="Suspected Oral Poisoning or Chemical Ingestion",
        title_pt="Suspeita de Intoxicação Oral ou Ingestão Química",
        default_safety_class="RED",
        search_terms=("poison", "poisoning", "intoxicacao", "intoxicação", "veneno", "overdose", "ciav", "ingestion"),
        non_drug_first_aid_en=("Remove remaining substance from mouth, preserve original container/label/plant sample, and call Poison Control immediately (Portugal CIAV: 800 250 250; Emergency: 112).", "Place drowsy/unconscious victims in lateral recovery position monitoring airway."),
        non_drug_first_aid_pt=("Retirar resíduos visíveis da boca, guardar embalagem/rótulo original e ligar imediatamente para o CIAV (800 250 250) ou 112.", "Se sonolento ou inconsciente, colocar em Posição Lateral de Segurança."),
        red_flag_stop_conditions=("NEVER induce vomiting, NEVER give milk/oil/vinegar/lemon to 'neutralize' caustics or fuels, and NEVER give activated charcoal unless explicitly ordered by CIAV / clinician!",),
        linked_drug_ids=("activated_charcoal_ref",),
    ),
    ClinicalConditionEntry(
        slug="insect-stings-dermatitis",
        title_en="Insect Stings, Tick Removal & Contact Dermatitis",
        title_pt="Picadas de Inseto, Remoção de Carraças e Dermatite",
        default_safety_class="AMBER",
        search_terms=("insect", "sting", "tick", "carraca", "carraça", "mosquito", "itch", "prurido", "dermatitis"),
        non_drug_first_aid_en=("Scrape bee stinger sideways with fingernail/card (avoid squeezing venom sac), wash with soap and potable water, and apply wrapped cool pack.", "Ticks: grasp with fine tweezers right at skin surface and pull straight upward steadily — NEVER burn or apply petroleum jelly/alcohol before removal; log date and watch 30 days for bull's-eye rash/fever."),
        non_drug_first_aid_pt=("Raspar ferrão lateralmente sem espremer, lavar com água e sabão e aplicar frio envolvido em pano.", "Carraças: puxar a direito junto à pele com pinça fina (nunca pôr azeite/álcool/fogo antes de extrair); vigiar febre ou mancha em alvo durante 30 dias."),
        red_flag_stop_conditions=("Call 112 immediately for throat/mouth stings or systemic anaphylaxis signs; seek medical evaluation for expanding erythema migrans rash or fever after tick bite.",),
        linked_drug_ids=("cetirizine", "loratadine", "diphenhydramine", "hydrocortisone_topical_1pct", "doxycycline_rx_ref"),
    ),
    ClinicalConditionEntry(
        slug="eye-splash-foreign-body",
        title_en="Eye Chemical Splash or Loose Foreign Body",
        title_pt="Projeção Química Ocular ou Corpo Estranho Solto",
        default_safety_class="RED",
        search_terms=("eye", "olho", "ocular", "chemical splash", "lye eye", "soda caustica olho"),
        non_drug_first_aid_en=("CHEMICAL SPLASH (acid, alkali/lime/cement/bleach): Irrigate IMMEDIATELY with continuous gentle stream of clean water or 0.9% saline for 20–30+ minutes holding eyelids open, pouring from inner corner outward so runoff misses the uninjured eye.",),
        non_drug_first_aid_pt=("PROJEÇÃO QUÍMICA (lixívia, soda cáustica, cal, cimento, ácido): Lavar IMEDIATAMENTE com fio contínuo de água limpa ou soro durante 20–30+ minutos com pálpebras abertas, do canto interno para fora para proteger o outro olho.",),
        red_flag_stop_conditions=("NEVER pour acid/vinegar into an eye to 'neutralize' alkali, NEVER rub the eye, and NEVER remove an object embedded/penetrating the eyeball (shield both eyes without pressure and call 112!).",),
        linked_drug_ids=(),
    ),
    ClinicalConditionEntry(
        slug="venomous-snakebite-envenomation",
        title_en="Venomous Snakebite & Envenomation (Pit Vipers / Elapids)",
        title_pt="Mordedura de Cobra Venenosa / Envenenamento Ofídico",
        default_safety_class="RED",
        search_terms=("snakebite", "snake bite", "rattlesnake", "cottonmouth", "water moccasin", "copperhead", "viper", "cobra", "coral snake", "envenomation", "fang"),
        non_drug_first_aid_en=(
            "Move out of striking distance calmly; keep the casualty calm, still, and resting — physical exertion accelerates lymphatic venom spread.",
            "IMMEDIATELY remove rings, watches, bracelets, and tight boots/clothing BEFORE rapid progressive limb swelling causes ischemia.",
            "Immobilize the bitten limb in a neutral comfortable position at or slightly below heart level; clean surface gently with soap/water and cover lightly with clean dry dressing.",
            "Mark the leading edge of swelling/tenderness with a pen and timestamp every 15–30 minutes to track progression; evacuate urgently to an antivenom-capable hospital.",
        ),
        non_drug_first_aid_pt=(
            "Afastar-se da cobra sem tentar capturá-la; manter a vítima calma e imóvel — esforço físico acelera a dispersão linfática do veneno.",
            "Remover IMEDIATAMENTE anéis, relógios, pulseiras e calçado/roupa apertada ANTES que o edema progrida.",
            "Imobilizar o membro afetado em posição neutra ao nível ou ligeiramente abaixo do coração; marcar o limite do inchaço com caneta e hora a cada 15–30 min e evacuar para antiveneno hospitalar.",
        ),
        red_flag_stop_conditions=(
            "NEVER cut or incise fang marks, NEVER suck out venom by mouth or commercial 'extractor' pump, NEVER apply a tourniquet or tight constricting band, NEVER apply ice/cold packs, and NEVER give aspirin/NSAIDs (pit-viper venom causes coagulopathy/bleeding) or alcohol!",
            "Call 112 / Poison Control immediately; watch for shock, coagulopathy/bleeding gums, drooping eyelids, slurred speech, or respiratory paralysis (elapid/coral snake).",
        ),
        linked_drug_ids=("paracetamol",),
    ),
    ClinicalConditionEntry(
        slug="sucking-chest-wound-pneumothorax",
        title_en="Open / Sucking Chest Wound & Pneumothorax Stabilization",
        title_pt="Ferida Torácica Aberta / Pneumotórax Aspirativo",
        default_safety_class="RED",
        search_terms=("sucking chest wound", "chest wound", "pneumothorax", "thoracic", "bubbling chest", "open chest", "gunshot chest", "stab chest"),
        non_drug_first_aid_en=(
            "IMMEDIATELY seal an open/bubbling chest wound during EXHALATION using a clean airtight occlusive barrier (commercial vented chest seal preferred; improvised heavy plastic sheeting/foil/credit-card wrapper if unavailable).",
            "Tape the improvised occlusive dressing on THREE (3) sides only (leave the bottom/dependent edge open as a one-way flutter valve so trapped air can escape on exhalation without drawing air in on inhalation). Check the back/axilla for an exit wound!",
            "Position a conscious casualty sitting upright or leaning slightly toward the injured side if tolerated; monitor breathing continuously.",
            "If breathing becomes progressively harder, lips turn blue, or agitation/shock worsens (suspected tension pneumothorax), briefly lift/burp one corner of the dressing during exhalation to let trapped air hiss out, then re-seal.",
        ),
        non_drug_first_aid_pt=(
            "Selar IMEDIATAMENTE a ferida torácica aberta durante a EXPIRAÇÃO com penso oclusivo estanque (selo torácico ventilado ou plástico limpo espesso).",
            "Fixar o penso improvisado apenas em TRÊS (3) lados (deixando o bordo inferior aberto como válvula unidirecional); verificar sempre costas/axilas quanto a orifício de saída.",
            "Manter a vítima consciente sentada ou ligeiramente inclinada para o lado lesado; se a falta de ar agravar rapidamente (pneumotórax hipertensivo), levantar brevemente um canto do selo na expiração para aliviar ar preso.",
        ),
        red_flag_stop_conditions=(
            "Call 112 / evacuate immediately — penetrating chest trauma requires urgent surgical thoracostomy.",
            "HARD LAYPERSON STOP: Non-clinicians MUST NEVER attempt needle chest decompression or improvised surgical chest tubes (high risk of fatal laceration of heart, aorta, or intercostal vessels).",
        ),
        linked_drug_ids=(),
    ),
)


class FormularyNavigator:
    """Bilingual Condition Spine + Drug Monograph Search + Comparator + Offline OpenFDA Importer."""

    def __init__(self, conn: sqlite3.Connection) -> None:
        self.conn = conn
        self._by_id: dict[str, FormularyMonograph] = {m.drug_id: m for m in BUILT_IN_MONOGRAPHS}
        self._conditions: dict[str, ClinicalConditionEntry] = {c.slug: c for c in CLINICAL_CONDITIONS_SPINE}

    def _has_openfda_table(self) -> bool:
        row = self.conn.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name='imported_openfda_labels'"
        ).fetchone()
        return row is not None

    def _ensure_openfda_table(self) -> None:
        self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS imported_openfda_labels (
                label_id TEXT PRIMARY KEY,
                brand_name TEXT NOT NULL,
                generic_name TEXT NOT NULL,
                route TEXT NOT NULL,
                product_type TEXT NOT NULL,
                indications TEXT NOT NULL,
                contraindications TEXT NOT NULL,
                warnings TEXT NOT NULL,
                drug_interactions TEXT NOT NULL,
                storage_and_handling TEXT NOT NULL,
                effective_time TEXT NOT NULL
            ) STRICT
            """
        )

    def list_conditions(self) -> list[dict[str, Any]]:
        return [
            {
                "slug": c.slug,
                "title_en": c.title_en,
                "title_pt": c.title_pt,
                "default_safety_class": c.default_safety_class,
                "linked_drugs_count": len(c.linked_drug_ids),
                "source_doc_id": c.source_doc_id,
            }
            for c in CLINICAL_CONDITIONS_SPINE
        ]

    def get_condition_detail(self, slug: str, *, country: str = "PT") -> dict[str, Any] | None:
        cond = self._conditions.get(slug.strip().lower())
        if not cond:
            return None
        drugs = [self._serialize_monograph(self._by_id[did], country=country) for did in cond.linked_drug_ids if did in self._by_id]
        # Also attach matching imported OpenFDA OTC labels by indication keywords
        openfda_matches = self.search_drugs(cond.search_terms[0], scope="indication", limit=6, country=country)["openfda_imported_results"]
        cond_dict = asdict(cond)
        if (country or "PT").strip().upper() != "PT":
            cond_dict["non_drug_first_aid_en"] = [localize_clinical_text(s, country) for s in cond.non_drug_first_aid_en]
            cond_dict["red_flag_stop_conditions"] = [localize_clinical_text(s, country) for s in cond.red_flag_stop_conditions]
        return {
            "safety_banner": localized_clinical_safety_banner(country),
            "condition": cond_dict,
            "verified_reference_monographs": drugs,
            "openfda_imported_matches": openfda_matches,
        }

    @staticmethod
    def _serialize_monograph(m: FormularyMonograph, *, country: str = "PT") -> dict[str, Any]:
        d = asdict(m)
        if (country or "PT").strip().upper() != "PT":
            d["route"] = localize_clinical_text(m.route, country)
            d["contraindications"] = [localize_clinical_text(s, country) for s in m.contraindications]
            d["renal_hepatic_pregnancy"] = [localize_clinical_text(s, country) for s in m.renal_hepatic_pregnancy]
        d["autonomous_dosing_allowed"] = False
        d["dosing_gate_notice"] = (
            "AEGIS-M4 Domain 08 Law: Autonomous patient dosing calculation is blocked for non-clinicians. "
            "Verify exact package insert (FDA SPL / official manufacturer leaflet) and consult a licensed clinician/pharmacist."
            if (country or "PT").strip().upper() != "PT"
            else (
                "AEGIS-M4 Domain 08 Law: Autonomous patient dosing calculation is blocked for non-clinicians. "
                "Verify exact package insert (Folheto Informativo / FDA SPL label) and consult a licensed clinician/pharmacist."
            )
        )
        return d

    def search_drugs(
        self,
        query: str,
        *,
        scope: str = "all",  # name | indication | all
        route: str | None = None,
        limit: int = 20,
        country: str = "PT",
    ) -> dict[str, Any]:
        q = query.strip().lower()
        built_in_hits: list[dict[str, Any]] = []
        for m in BUILT_IN_MONOGRAPHS:
            if route and route.lower() not in m.route.lower():
                continue
            name_blob = f"{m.drug_id} {m.generic_name} {' '.join(m.brand_examples)} {m.atc_code}".lower()
            ind_blob = f"{m.indications_en} {m.indications_pt}".lower()
            hay = name_blob if scope == "name" else (ind_blob if scope == "indication" else f"{name_blob} {ind_blob}")
            if not q or q in hay or any(tok in hay for tok in q.split() if len(tok) >= 3):
                built_in_hits.append(self._serialize_monograph(m, country=country))
            if len(built_in_hits) >= limit:
                break

        # Query locally imported OpenFDA labels (collapsed by brand_name + generic_name just like NOMAD!)
        openfda_hits: list[dict[str, Any]] = []
        if self._has_openfda_table():
            like_pat = f"%{q}%"
            if scope == "name":
                sql = """
                    SELECT MIN(label_id) AS label_id, brand_name, generic_name, route, product_type,
                           indications, contraindications, warnings, drug_interactions, storage_and_handling,
                           COUNT(*) AS collapsed_label_count
                    FROM imported_openfda_labels
                    WHERE lower(brand_name || ' ' || generic_name) LIKE ?
                """
                params: list[Any] = [like_pat]
            else:
                sql = """
                    SELECT MIN(label_id) AS label_id, brand_name, generic_name, route, product_type,
                           indications, contraindications, warnings, drug_interactions, storage_and_handling,
                           COUNT(*) AS collapsed_label_count
                    FROM imported_openfda_labels
                    WHERE lower(brand_name || ' ' || generic_name || ' ' || indications) LIKE ?
                """
                params = [like_pat]
            if route:
                sql += " AND lower(route) LIKE ?"
                params.append(f"%{route.lower()}%")
            sql += " GROUP BY lower(brand_name), lower(generic_name) ORDER BY generic_name ASC LIMIT ?"
            params.append(limit)
            rows = self.conn.execute(sql, params).fetchall()
            openfda_hits = [dict(r) for r in rows]

        # Match relevant clinical conditions from the spine
        matching_conditions = [
            {"slug": c.slug, "title_en": c.title_en, "title_pt": c.title_pt, "default_safety_class": c.default_safety_class}
            for c in CLINICAL_CONDITIONS_SPINE
            if q and (q in f"{c.title_en} {c.title_pt} {' '.join(c.search_terms)}".lower())
        ]

        return {
            "query": query,
            "scope": scope,
            "safety_banner": localized_clinical_safety_banner(country),
            "built_in_monographs": built_in_hits,
            "openfda_imported_results": openfda_hits,
            "related_conditions": matching_conditions,
        }

    def compare_drugs(self, drug_ids: list[str], *, country: str = "PT") -> dict[str, Any]:
        cleaned = []
        for d in drug_ids:
            k = d.strip().lower()
            if k and k not in cleaned:
                cleaned.append(k)
        if len(cleaned) < 2 or len(cleaned) > MAX_DRUG_COMPARE:
            raise ValueError(f"Provide between 2 and {MAX_DRUG_COMPARE} distinct drug_ids to compare.")

        selected: list[FormularyMonograph] = []
        missing: list[str] = []
        for did in cleaned:
            if did in self._by_id:
                selected.append(self._by_id[did])
            else:
                missing.append(did)
        if missing:
            raise KeyError(f"Unknown built-in drug_id(s): {', '.join(missing)}")

        differentials: list[str] = [
            "CRITICAL INTERACTION LAW: Absence of a listed cross-interaction below NEVER establishes that these medications are safe to combine together.",
            "AUTONOMOUS DOSING LOCK: Verify exact manufacturer leaflet and licensed clinician/pharmacist guidance before use.",
        ]
        ids_set = {m.drug_id for m in selected}
        if ids_set & {"ibuprofen", "acetylsalicylic_acid"}:
            differentials.append(
                "NSAID / BLEEDING & RENAL ALERT: Ibuprofen and Acetylsalicylic Acid carry acute kidney injury risk during dehydration/heatwave/diarrhea and GI bleeding risk (unlike Paracetamol)."
            )
        if "acetylsalicylic_acid" in ids_set:
            differentials.append(
                "PEDIATRIC REYE'S SYNDROME BAN: Acetylsalicylic Acid (Aspirin) is strictly contraindicated in children/adolescents with viral illness or fever."
            )
        if "paracetamol" in ids_set:
            differentials.append(
                "HEPATIC & FELINE ALERT: Paracetamol avoids GI/renal NSAID toxicity when hydrated, but causes fatal liver failure in overdose/malnutrition and is 100% LETHAL to cats."
            )
        if any(m.access_category != "OTC_GENERAL" for m in selected):
            differentials.append(
                "RESTRICTED ACCESS MONOGRAPH PRESENT: One or more compared items are Prescription/Emergency-Rescue/Poison-Control-only references."
            )

        return {
            "safety_banner": localized_clinical_safety_banner(country),
            "compared_count": len(selected),
            "critical_safety_differentials": differentials,
            "monographs": [self._serialize_monograph(m, country=country) for m in selected],
        }

    def import_openfda_json_bytes(self, raw_bytes: bytes, filename: str = "drug-label.json", max_records: int = 5000) -> dict[str, Any]:
        """Ingest official OpenFDA SPL `drug-label-*.json` / `.json.gz` / `.zip` export 100% offline."""
        self._ensure_openfda_table()
        payload_bytes = raw_bytes
        fname_l = filename.lower()
        if fname_l.endswith(".gz") or raw_bytes[:2] == b"\x1f\x8b":
            payload_bytes = gzip.decompress(raw_bytes)
        elif fname_l.endswith(".zip") or raw_bytes[:4] == b"PK\x03\x04":
            with zipfile.ZipFile(io.BytesIO(raw_bytes)) as zf:
                json_names = [n for n in zf.namelist() if n.lower().endswith(".json")]
                if not json_names:
                    raise ValueError("ZIP archive contains no OpenFDA .json payload.")
                payload_bytes = zf.read(json_names[0])

        parsed = json.loads(payload_bytes.decode("utf-8", errors="replace"))
        results = parsed.get("results")
        if not isinstance(results, list):
            raise ValueError("Invalid OpenFDA JSON structure: top-level 'results' array is required.")

        def _join_field(obj: dict[str, Any], key: str, cap: int = 1800) -> str:
            val = obj.get(key)
            if isinstance(val, list):
                return " ".join(str(x).strip() for x in val if str(x).strip())[:cap]
            if isinstance(val, str):
                return val.strip()[:cap]
            return ""

        ingested = 0
        skipped = 0
        for item in results[:max_records]:
            if not isinstance(item, dict):
                skipped += 1
                continue
            ofda = item.get("openfda") if isinstance(item.get("openfda"), dict) else {}
            brand = _join_field(ofda, "brand_name", 180)
            generic = _join_field(ofda, "generic_name", 180)
            if not brand and not generic:
                skipped += 1
                continue
            label_id = str(item.get("id") or item.get("set_id") or f"{brand}-{generic}-{ingested}")[:120]
            route = _join_field(ofda, "route", 80) or "unspecified"
            ptype = _join_field(ofda, "product_type", 80) or "HUMAN DRUG"
            indications = _join_field(item, "indications_and_usage") or _join_field(item, "purpose")
            contras = _join_field(item, "contraindications") or _join_field(item, "do_not_use")
            warnings = _join_field(item, "warnings") or _join_field(item, "boxed_warning")
            interactions = _join_field(item, "drug_interactions") or _join_field(item, "ask_doctor_or_pharmacist")
            storage = _join_field(item, "storage_and_handling")
            eff = str(item.get("effective_time") or "openfda-offline")[:32]

            self.conn.execute(
                """
                INSERT OR REPLACE INTO imported_openfda_labels (
                    label_id, brand_name, generic_name, route, product_type,
                    indications, contraindications, warnings, drug_interactions,
                    storage_and_handling, effective_time
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    label_id,
                    brand or generic,
                    generic or brand,
                    route,
                    ptype,
                    indications,
                    contras,
                    warnings,
                    interactions,
                    storage,
                    eff,
                ),
            )
            ingested += 1
        self.conn.commit()
        total_now = self.conn.execute("SELECT COUNT(*) FROM imported_openfda_labels").fetchone()[0]
        return {
            "source_filename": filename,
            "ingested_count": ingested,
            "skipped_count": skipped,
            "total_openfda_labels_stored": int(total_now),
            "safety_policy": MANDATORY_CLINICAL_SAFETY_BANNER,
        }

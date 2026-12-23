"""Roman Urdu versions of the sample FAQ answers (SAMPLE DATA).

Key = the English FAQ question in sample_data.FAQS. The chatbot shows this
answer when the student writes in Roman Urdu. Admins can edit it in the panel
("Answer in Roman Urdu").
"""

FEE_NOTE_UR = "Yeh sample figures hain. KUM accounts office se tasdeeq karein."

# program code -> (description_ur, eligibility criteria_ur)
PROGRAMS_UR = {
    "BSCS": (
        "4 saal ki degree jis mein programming, data structures, databases, networks, artificial "
        "intelligence aur software development parhaya jata hai.",
        "Intermediate (FSc Pre-Engineering, ICS ya equivalent) mein kam az kam 50% marks. FSc "
        "Pre-Medical students bhi apply kar sakte hain, lekin HEC policy ke mutabiq pehle saal mein "
        "Mathematics ke deficiency courses pass karne honge."),
    "BSSE": (
        "4 saal ki degree jis mein bare software systems ki design, tayyari, testing aur management "
        "sikhayi jati hai.",
        "Intermediate (FSc Pre-Engineering, ICS ya equivalent) mein kam az kam 50% marks. FSc "
        "Pre-Medical students ko Mathematics ke deficiency courses pass karne honge (HEC policy)."),
    "BSIT": (
        "4 saal ki degree jis mein networks, web development, cloud systems, databases aur IT "
        "management shamil hain.",
        "Intermediate (ICS, FSc Pre-Engineering, I.Com with Computer ya equivalent) mein kam az kam "
        "45% marks. Pre-Medical students ko Mathematics ke deficiency courses pass karne honge."),
    "BBA": (
        "4 saal ki degree jis mein management, marketing, finance, accounting, human resources aur "
        "karobar (entrepreneurship) parhaya jata hai.",
        "Kisi bhi group (FA, FSc, I.Com, ICS) mein Intermediate ya equivalent, kam az kam 45% marks ke saath."),
    "BSENG": (
        "4 saal ki degree jis mein English literature aur linguistics ke saath creative writing aur "
        "English parhane ke courses shamil hain.",
        "Kisi bhi group mein Intermediate ya equivalent, kam az kam 45% marks ke saath."),
    "BSTHM": (
        "4 saal ki degree jis mein tourism planning, hotel operations, travel aur events management "
        "parhaya jata hai. Yeh Murree mein parhayi jati hai jo mulk ka bara tourist maqam hai.",
        "Kisi bhi group mein Intermediate ya equivalent, kam az kam 45% marks ke saath."),
    "BSMATH": (
        "4 saal ki degree jis mein pure aur applied mathematics, statistics aur computational methods "
        "parhaye jate hain.",
        "Mathematics ke saath Intermediate (FSc Pre-Engineering, ICS with Mathematics, FA with "
        "Mathematics ya equivalent) mein kam az kam 45% marks."),
    "BSPHY": (
        "4 saal ki degree jis mein classical aur modern physics, electronics aur laboratory ka kaam "
        "shamil hai.",
        "Physics aur Mathematics ke saath Intermediate (FSc Pre-Engineering ya equivalent) mein kam az "
        "kam 45% marks."),
}

# English document name -> (name_ur, description_ur, required_for_ur)
DOCUMENTS_UR = {
    "Matric (SSC) certificate / result card":
        ("Matric (SSC) ki sanad / result card", "Do attested photocopies", "Tamam programs"),
    "Intermediate (HSSC) certificate / result card":
        ("Intermediate (HSSC) ki sanad / result card", "Do attested photocopies", "Tamam programs"),
    "CNIC or B-Form of the applicant":
        ("Umeedwar ka CNIC ya B-Form", "Do photocopies", "Tamam programs"),
    "CNIC of father or guardian":
        ("Walid ya sarparast ka CNIC", "Aik photocopy", "Tamam programs"),
    "Passport-size photographs":
        ("Passport size tasaveer", "Chaar taaza tasaveer, neeli (blue) background ke saath", "Tamam programs"),
    "Application fee deposit slip":
        ("Application fee ki deposit slip", "Rs 1,000 application fee ki asal slip", "Tamam programs"),
    "Domicile certificate":
        ("Domicile certificate", "Aik attested photocopy", "Tamam programs"),
    "Character certificate":
        ("Character certificate", "Pichle taleemi idare se", "Tamam programs"),
    "Migration certificate":
        ("Migration certificate", "BISE Rawalpindi ke ilawa kisi aur board ke students ke liye", "Doosre boards"),
    "IBCC equivalence certificate":
        ("IBCC equivalence certificate", "O-Level / A-Level aur ghair mulki degree walon ke liye",
         "O/A Level students"),
    "Hafiz-e-Quran certificate":
        ("Hafiz-e-Quran certificate", "Sirf agar Hafiz-e-Quran ke izafi marks chahiye hon", "Agar lagu ho"),
    "Disability certificate":
        ("Mazoori (disability) certificate", "Sirf special persons quota ke liye", "Agar lagu ho"),
}

# English deadline title -> (title_ur, description_ur)
DEADLINES_UR = {
    "Online applications open": ("Online applications ka aaghaz", "Admission portal par apply karein"),
    "Last date to submit application": ("Application jama karwane ki akhri tareekh",
                                        "Online form + Rs 1,000 fee"),
    "Entry test": ("Entry test", "KUM campus, Kashmir Point mein"),
    "First merit list": ("Pehli merit list", "kum.edu.pk aur notice boards par"),
    "Fee submission (first merit list)": ("Fee jama karwana (pehli merit list)", "Bank challan ke zariye"),
    "Second merit list": ("Doosri merit list", "Agar seats khali hon"),
    "Classes begin": ("Classes ka aaghaz", ""),
}

FAQ_ANSWERS_UR = {
    "How can I apply for admission at KUM?":
        "Admission online hota hai:\n• kum.edu.pk par admission portal kholein aur account banayein\n"
        "• Form bharein aur program(s) chunein\n• Apne documents aur tasveer upload karein\n"
        "• Bank challan ke zariye Rs 1,000 application fee jama karwayein\n"
        "• Form submit karein aur entry test aur interview ke liye print copy apne paas rakhein.",
    "Where can I get the admission form?":
        "Admission form KUM ke admission portal (kum.edu.pk) par online dastyab hai. Kaghazi form ki "
        "zaroorat nahi. Agar internet nahi hai to admission office office timings mein form bharne "
        "mein madad karta hai.",
    "What is the application processing fee?":
        "Application processing fee **Rs 1,000** hai (wapis nahi hoti). Yeh admission portal se bane "
        "bank challan ke zariye jama karwayein aur asal deposit slip sambhal kar rakhein.",
    "Can I apply for more than one program?":
        "Ji haan. Aik hi form par preference ke hisaab se teen programs tak chun sakte hain. Teeno "
        "preferences ke liye aik hi application fee kaafi hai.",
    "Can I apply while my intermediate result is awaited?":
        "Ji haan. Jin ka result abhi nahi aya woh Part-I (11th class) ke marks par apply kar sakte hain. "
        "Final Intermediate result muqarrara tareekh tak jama karwane tak admission provisional rahega.",
    "How will I know if I am selected?":
        "Merit lists kum.edu.pk aur university ke notice boards par lagti hain. Select hone walon ko "
        "SMS/email bhi aati hai. Aap admission portal par login kar ke bhi apna status dekh sakte hain.",
    "Can I change my application after submitting it?":
        "Akhri tareekh se pehle apne application number ke saath admission office se rabta karein. "
        "Choti tabdeeliyan (maslan marks ya program preference) deadline se pehle ho sakti hain.",
    "Does KUM offer admissions in Spring and Fall?":
        "Ji haan. KUM aam tor par saal mein do dafa admission deta hai: Fall (taqreeban July se "
        "September) aur Spring (taqreeban January se February), program ke hisaab se.",
    "Is there an interview for admission?":
        "Kuch departments entry test ke baad mukhtasar interview ya documents ki verification karte "
        "hain. Shortlist hone walon ko department tareekh bata dega.",
    "Can pre-medical students apply for BSCS?":
        "Ji haan. FSc Pre-Medical students BSCS, BSSE aur BSIT ke liye apply kar sakte hain, lekin HEC "
        "ke mutabiq pehle saal mein Mathematics ke deficiency courses pass karne honge.",
    "Is there an age limit for admission?":
        "KUM mein BS admission ke liye umar ki koi upper had nahi, bas academic eligibility poori honi chahiye.",
    "Can O-Level and A-Level students apply?":
        "Ji haan. O-Level aur A-Level students IBCC se equivalence certificate le kar application ke "
        "saath lagayein.",
    "Can I get admission with less than 45% marks?":
        "Nahi. Intermediate mein kam az kam 45% marks zaroori hain (BSCS aur BSSE ke liye 50%). Is se "
        "kam marks wale eligible nahi.",
    "Is lateral entry available in BS 5th semester?":
        "Ji haan, kuch programs mein. 14 saal taleem (ADP, BA/BSc) aur mutaliqa subject mein kam az kam "
        "50% marks wale 5th semester ke liye apply kar sakte hain.",
    "Are DAE holders eligible for BS?":
        "Ji haan. DAE holders mutaliqa programs (maslan DAE Computer wale BSCS/BSIT) ke liye IBCC "
        "equivalence certificate aur zaroori marks ke saath apply kar sakte hain.",
    "Can I pay the fee in installments?":
        "Ji haan. Likhit darkhwast par Treasurer ki manzoori se semester tuition do qiston mein jama ho "
        "sakti hai. Admission fee poori aik saath jama karni hoti hai.",
    "Is the fee refundable?":
        "KUM HEC ki refund policy follow karti hai: classes shuru hone se pehle ya pehle 7 din mein "
        "poori fee wapis (admission fee ke ilawa), 8 se 15 din mein 50%, aur us ke baad koi refund nahi.",
    "How can I pay the fee?":
        "Admission portal se fee challan download karein aur muqarrar bank ki kisi bhi branch ya online "
        "banking se jama karwayein. Jama shuda challan ki copy sambhal kar rakhein.",
    "Is there a fine for late fee payment?":
        "Ji haan. Due date ke baad Rs 100 rozana jurmana lagta hai. Extended date ke baad seat cancel "
        "ho sakti hai.",
    "Is the fee charged per semester or per year?":
        "Tuition fee har semester li jati hai (saal mein do semester). Admission fee sirf aik dafa, "
        "admission ke waqt di jati hai.",
    "Is the fee the same for evening programs?":
        "Evening (self-supporting) programs ki tuition aam tor par taqreeban 20% zyada hoti hai. Apne "
        "program ki sahi fee admission office se maloom karein.",
    "Can I apply after the last date?":
        "Aam tor par akhri tareekh ke baad applications qabool nahi hotin. Kabhi kabhi university "
        "tareekh barha deti hai. kum.edu.pk check karein ya admission office ko call karein.",
    "When will classes start?":
        "Spring 2027 session ki classes **08 March 2027** se shuru hone ki tawaqqo hai (sample tareekh).",
    "When do admissions open?":
        "Spring 2027 ki online applications **05 January 2027** se shuru hongi (sample tareekh). Fall "
        "admissions aam tor par July ke qareeb khulte hain.",
    "Do documents need to be attested?":
        "Ji haan. Photocopies kisi gazetted officer (Grade 17 ya us se upar) se attested honi chahiye. "
        "Verification ke liye asal documents saath layein.",
    "What if I don't have a CNIC?":
        "Agar aap ki umar 18 saal se kam hai aur CNIC nahi hai to NADRA ka B-Form (Form-B) jama karwa "
        "sakte hain.",
    "Do I need to submit original documents?":
        "Nahi. Sirf attested copies jama hoti hain. Asal documents sirf verification ke waqt dikhaye "
        "jate hain aur foran wapis kar diye jate hain.",
    "Is a domicile certificate required?":
        "Ji haan. Admission aur quota seats ke liye domicile certificate zaroori hai.",
    "Does KUM offer MS or MPhil programs?":
        "Ji haan, kuch departments MS/MPhil karwate hain (maslan Computer Science, English aur "
        "Mathematics). Eligibility mutaliqa field mein 16 saal taleem hai. Taaza list ke liye admission "
        "notice dekhein.",
    "Is KUM recognized by HEC?":
        "Ji haan. Kohsar University Murree Hukumat-e-Punjab ki 2020 mein qaim ki gayi sarkari "
        "university hai aur Higher Education Commission (HEC) Pakistan se recognized hai.",
    "What is the duration of BS programs?":
        "BS programs 4 saal (8 semesters) ke hote hain aur aam tor par 130 se 136 credit hours hote hain.",
    "Are evening programs available?":
        "Kuch programs, maslan BSCS, kaafi students hon to evening shift mein bhi chalte hain. Is "
        "session ke evening programs ke liye admission notice dekhein.",
    "What is the medium of instruction?":
        "Parhai English mein hoti hai (Urdu jaise language courses ke ilawa).",
    "Does KUM offer an Associate Degree (ADP)?":
        "Associate Degree Programs session ke hisaab se kuch shobon mein karwaye jate hain. Taaza list "
        "admission office se maloom karein.",
    "What scholarships are available?":
        "Students yeh scholarships le sakte hain:\n• HEC Need-Based Scholarship\n• Ehsaas / Benazir "
        "Undergraduate Scholarship\n• Punjab Educational Endowment Fund (PEEF)\n• Top students ke liye "
        "KUM merit scholarships\n• Yateem, special persons aur behan bhaiyon ke liye fee mein riayat\n"
        "Elaan admission ke baad kum.edu.pk par hota hai.",
    "How do I apply for a need-based scholarship?":
        "Admission ke baad jab elaan ho to need-based scholarship form bharein, aamdani ka saboot "
        "(salary slip ya income affidavit) aur bijli/gas ke bill lagayein, aur Financial Aid Office mein "
        "jama karwayein. Shortlist students ka interview hota hai.",
    "Is there a merit scholarship for toppers?":
        "Ji haan. Har class mein sab se zyada GPA wale students ko har semester merit scholarship "
        "(tuition fee maaf) milti hai.",
    "Are there fee concessions for orphans and special persons?":
        "Ji haan. Yateem aur special persons tuition fee mein riayat ke liye apply kar sakte hain. Aik "
        "waqt mein KUM mein parhne wale behan bhai ko sibling discount mil sakta hai. Financial Aid "
        "Office mein apply karein.",
    "Is the Ehsaas undergraduate scholarship available at KUM?":
        "Ji haan. KUM sarkari university hai, is liye eligible students elaan hone par HEC portal par "
        "Ehsaas/Benazir Undergraduate Scholarship ke liye apply kar sakte hain. Is mein tuition aur "
        "mahana wazifa dono shamil hain.",
    "Does KUM provide hostel facility?":
        "Ji haan, larkon aur larkiyon ke liye mehdood hostel seats hain. Seats merit aur ghar se faasle "
        "ki buniyad par milti hain. Murree se bahar ke students ko tarjeeh di jati hai.",
    "What are the hostel charges?":
        "Sample hostel charges: kamre ka kiraya taqreeban Rs 6,000 mahana aur aik dafa Rs 10,000 security. "
        "Mess ka kharcha alag hai (taqreeban Rs 9,000 se 11,000 mahana).",
    "How can I apply for a hostel seat?":
        "Admission milne ke baad Hostel Office mein (ya elaan ho to online) admission letter aur "
        "CNIC/B-Form ki copy ke saath hostel form bharein. Allotment merit aur faasle par hoti hai.",
    "Is there a separate hostel for girls?":
        "Ji haan. Larkiyon ke liye alag aur mehfooz rehaish hai, jahan resident warden mojood hoti hain.",
    "Is transport facility available?":
        "University transport Murree aur aas paas ke chand routes par chalti hai. Transport charges alag "
        "hain aur har semester jama hote hain. Routes ke liye Transport Office se rabta karein.",
    "Is there an entry test for admission?":
        "Ji haan. Zyada tar BS programs ke liye KUM admission test zaroori hai. Is ki jagah valid HEC "
        "USAT ya NTS NAT score bhi qabool ho sakta hai (sample policy).",
    "What is the pattern of the entry test?":
        "Test mein 90 minute mein 100 MCQs hote hain: English (25), Mathematics ya subject (35), "
        "Analytical reasoning (25) aur General knowledge (15). Syllabus Intermediate level ka hai.",
    "Can I use an NTS or USAT score instead?":
        "Ji haan. Pichle 12 mahine ka valid NTS NAT ya HEC USAT score KUM admission test ki jagah jama "
        "karwa sakte hain.",
    "What are the passing marks for the entry test?":
        "Merit list mein aane ke liye entry test mein kam az kam 40% marks zaroori hain.",
    "Where is the entry test held?":
        "Entry test KUM campus, Kashmir Point, Murree mein hota hai. Hall aur waqt roll number slip par "
        "likha hota hai.",
    "How is merit calculated?":
        "Sample merit formula:\n• Matric marks: 10%\n• Intermediate marks: 40%\n• Entry test: 50%\n"
        "Hafiz-e-Quran ko verification ke baad 20 izafi marks milte hain.",
    "What was last year's closing merit?":
        "Pichle session ka sample closing merit (aggregate):\n• BSCS: 72%\n• BSSE: 70%\n• BSIT: 64%\n"
        "• BBA: 62%\n• BS English: 60%\n• BS Mathematics: 58%\n• BS Physics: 57%\n• BS THM: 55%\n"
        "Merit har saal badalta hai.",
    "When will the merit list be displayed?":
        "Spring 2027 ki pehli merit list **19 February 2027** ko kum.edu.pk aur notice boards par lagne "
        "ki tawaqqo hai (sample tareekh).",
    "Are there reserved seats or quotas?":
        "Ji haan. Hukumati policy ke mutabiq special persons, sports, aqliyaton aur Murree/Kohsar ke "
        "ilaqon ke students ke liye seats makhsoos hain (sample).",
    "Do Hafiz-e-Quran students get extra marks?":
        "Ji haan. University committee ke test ke baad Hafiz-e-Quran ko merit mein 20 izafi marks milte hain.",
    "Where is the university located?":
        "Kohsar University Murree, Kashmir Point ke qareeb, District Murree, Punjab mein hai. Admission "
        "office Admin/Academic Block mein hai.",
    "What are the admission office timings?":
        "Admission office Monday se Friday, subah 9:00 se shaam 4:00 baje tak khula hota hai (sample timings).",
    "Is there a WhatsApp number for admission queries?":
        "Baraye meherbani official phone 051-9269171 ya email admissions@kum.edu.pk istemal karein. "
        "Admissions ke dauran WhatsApp helpline ka elaan ho to kum.edu.pk par dekhein.",
    "Is KUM co-education?":
        "Ji haan. KUM co-education university hai, aur larkiyon ke liye common rooms aur hostels jaisi "
        "alag sahuliyat mojood hain.",
    "Is there a dress code?":
        "Students se munasib aur saaf suthra libaas pehanne ki tawaqqo ki jati hai. Tafseel orientation "
        "par milne wali student handbook mein hai.",
    "What facilities are available on campus?":
        "Campus mein computer labs, library, Wi-Fi, cafeteria, medical room, sports ki sahuliyat aur "
        "chand routes par transport mojood hai.",
}

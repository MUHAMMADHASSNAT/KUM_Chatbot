"""SAMPLE DATA, FOR DEMONSTRATION ONLY.

!!! Replace all of this with official information before real use. !!!

Contact details, the Rs 1,000 application fee and the 45% / 50% minimum marks
are based on publicly posted KUM admission notices (2025-2026). Program fees,
dates, seats, merit figures, hostel charges and policies are realistic
EXAMPLES, not official figures. Always confirm at https://kum.edu.pk.
"""
from datetime import date

SAMPLE_NOTICE = ("SAMPLE DATA: fees, dates, seats and policies shown by this chatbot are "
                 "examples for a university project. Confirm all information with the KUM "
                 "admission office or kum.edu.pk.")

SETTINGS = [
    ("university_name", "University name", "Kohsar University Murree"),
    ("short_name", "Short name", "KUM"),
    ("admission_phone", "Admission office phone", "051-9269171"),
    ("admission_email", "Admission office email", "admissions@kum.edu.pk"),
    ("address", "Admission office address",
     "Admission Office, Admin/Academic Block, Kashmir Point, Murree, Punjab, Pakistan"),
    ("website", "Website", "https://kum.edu.pk"),
    ("office_hours", "Office hours", "Monday to Friday, 9:00 AM to 4:00 PM"),
    ("current_session", "Current admission session", "Spring 2027"),
    ("data_notice", "Notice shown on the chat page", SAMPLE_NOTICE),
]

# code, name, aliases, department, seats, shift, description, fee(adm, tuition, other), eligibility
PROGRAMS = [
    dict(code="BSCS", name="BS Computer Science",
         aliases="cs, computer science, computer sciences, comp sci, bs computer science",
         department="Department of Computer Science", seats=60, shift="Morning & Evening",
         description="A 4-year degree in programming, data structures, databases, networks, "
                     "artificial intelligence and software development.",
         fee=(20000, 52000, 6000),
         min_pct=50,
         criteria="Intermediate (FSc Pre-Engineering, ICS or equivalent) with at least 50% marks. "
                  "FSc Pre-Medical students may apply but must pass deficiency courses in "
                  "Mathematics within the first year, as per HEC policy.",
         test=True),
    dict(code="BSSE", name="BS Software Engineering",
         aliases="software engineering, software engg, software, bs software engineering",
         department="Department of Computer Science", seats=50, shift="Morning",
         description="A 4-year degree focused on designing, building, testing and managing "
                     "large software systems.",
         fee=(20000, 55000, 6000),
         min_pct=50,
         criteria="Intermediate (FSc Pre-Engineering, ICS or equivalent) with at least 50% marks. "
                  "FSc Pre-Medical students must clear Mathematics deficiency courses (HEC policy).",
         test=True),
    dict(code="BSIT", name="BS Information Technology",
         aliases="information technology, bs information technology",
         department="Department of Computer Science", seats=50, shift="Morning",
         description="A 4-year degree covering networks, web development, cloud systems, "
                     "databases and IT management.",
         fee=(20000, 48000, 6000),
         min_pct=45,
         criteria="Intermediate (ICS, FSc Pre-Engineering, I.Com with Computer, or equivalent) "
                  "with at least 45% marks. Pre-Medical students must clear Mathematics "
                  "deficiency courses.",
         test=True),
    dict(code="BBA", name="Bachelor of Business Administration",
         aliases="business administration, business, bba hons, bachelor of business administration",
         department="Department of Management Sciences", seats=60, shift="Morning",
         description="A 4-year degree in management, marketing, finance, accounting, human "
                     "resources and entrepreneurship.",
         fee=(18000, 45000, 5000),
         min_pct=45,
         criteria="Intermediate in any group (FA, FSc, I.Com, ICS) or equivalent with at least "
                  "45% marks.",
         test=True),
    dict(code="BSENG", name="BS English",
         aliases="english, bs english, english literature, english language, english linguistics",
         department="Department of English", seats=50, shift="Morning",
         description="A 4-year degree in English literature and linguistics, with courses in "
                     "creative writing and teaching English.",
         fee=(15000, 28000, 4000),
         min_pct=45,
         criteria="Intermediate in any group or equivalent with at least 45% marks.",
         test=True),
    dict(code="BSTHM", name="BS Tourism and Hospitality Management",
         aliases="tourism, hospitality, thm, tourism and hospitality, "
                 "tourism and hospitality management, hotel management, bs tourism",
         department="Department of Tourism and Hospitality", seats=40, shift="Morning",
         description="A 4-year degree in tourism planning, hotel operations, travel and events "
                     "management, taught in Murree, a leading tourist destination.",
         fee=(15000, 30000, 5000),
         min_pct=45,
         criteria="Intermediate in any group or equivalent with at least 45% marks.",
         test=True),
    dict(code="BSMATH", name="BS Mathematics",
         aliases="math, maths, mathematics, bs math, bs maths, bs mathematics",
         department="Department of Mathematics", seats=40, shift="Morning",
         description="A 4-year degree in pure and applied mathematics, statistics and "
                     "computational methods.",
         fee=(15000, 32000, 4000),
         min_pct=45,
         criteria="Intermediate with Mathematics (FSc Pre-Engineering, ICS with Mathematics, "
                  "FA with Mathematics, or equivalent) with at least 45% marks.",
         test=True),
    dict(code="BSPHY", name="BS Physics",
         aliases="physics, bs physics, applied physics",
         department="Department of Physics", seats=40, shift="Morning",
         description="A 4-year degree in classical and modern physics, electronics and "
                     "laboratory work.",
         fee=(15000, 34000, 5000),
         min_pct=45,
         criteria="Intermediate with Physics and Mathematics (FSc Pre-Engineering or equivalent) "
                  "with at least 45% marks.",
         test=True),
]

DEADLINES = [
    ("Online applications open", date(2027, 1, 5), "Spring 2027", "Apply on the admission portal"),
    ("Last date to submit application", date(2027, 2, 5), "Spring 2027", "Online form + Rs 1,000 fee"),
    ("Entry test", date(2027, 2, 12), "Spring 2027", "At KUM campus, Kashmir Point"),
    ("First merit list", date(2027, 2, 19), "Spring 2027", "On kum.edu.pk and notice boards"),
    ("Fee submission (first merit list)", date(2027, 2, 26), "Spring 2027", "Pay through the bank challan"),
    ("Second merit list", date(2027, 3, 1), "Spring 2027", "If seats remain"),
    ("Classes begin", date(2027, 3, 8), "Spring 2027", ""),
]

DOCUMENTS = [
    ("Matric (SSC) certificate / result card", "Two attested photocopies", "All programs"),
    ("Intermediate (HSSC) certificate / result card", "Two attested photocopies", "All programs"),
    ("CNIC or B-Form of the applicant", "Two photocopies", "All programs"),
    ("CNIC of father or guardian", "One photocopy", "All programs"),
    ("Passport-size photographs", "Four recent photographs with blue background", "All programs"),
    ("Application fee deposit slip", "Original slip of the Rs 1,000 application fee", "All programs"),
    ("Domicile certificate", "One attested photocopy", "All programs"),
    ("Character certificate", "From the last institution attended", "All programs"),
    ("Migration certificate", "For students from boards other than BISE Rawalpindi", "Other boards"),
    ("IBCC equivalence certificate", "For O-Level / A-Level and foreign qualifications", "O/A Level students"),
    ("Hafiz-e-Quran certificate", "Only if claiming the Hafiz-e-Quran extra marks", "If applicable"),
    ("Disability certificate", "Only for the special-persons quota", "If applicable"),
]

# topic, question, alternative wordings, answer, program code (optional)
FAQS = [
    # ---------------- admission process
    ("admission_process", "How can I apply for admission at KUM?",
     ["How to apply for admission", "What is the admission procedure?", "admission ka tareeqa kya hai",
      "apply kaise karna hai", "online application process"],
     "Admission is online:\n• Open the admission portal on kum.edu.pk and create an account\n"
     "• Fill in the form and choose your program(s)\n• Upload your documents and photo\n"
     "• Pay the Rs 1,000 application fee through the bank challan\n"
     "• Submit the form and keep a printed copy for the entry test and interview."),
    ("admission_process", "Where can I get the admission form?",
     ["Is the admission form available online?", "admission form kahan se milega",
      "download admission form"],
     "The admission form is available online on the KUM admission portal (kum.edu.pk). "
     "Paper forms are not needed. If you have no internet access, the admission office can help you "
     "fill it in during office hours."),
    ("fee", "What is the application processing fee?",
     ["How much is the admission form fee?", "form ki fees kitni hai", "application fee amount",
      "processing fee for admission form"],
     "The application processing fee is **Rs 1,000** (non-refundable). Pay it through the bank "
     "challan generated by the admission portal and keep the original deposit slip."),
    ("admission_process", "Can I apply for more than one program?",
     ["Can I choose multiple programs?", "kya main do program mein apply kar sakta hun",
      "apply in more than one department"],
     "Yes. You can select up to three programs in order of preference on the same form. One "
     "application fee covers all three preferences."),
    ("admission_process", "Can I apply while my intermediate result is awaited?",
     ["Result awaiting students can apply?", "result nahi aya kya apply kar sakta hun",
      "apply on the basis of part 1 marks"],
     "Yes. Result-awaiting candidates can apply on the basis of their Part-I (11th class) marks. "
     "Admission stays provisional until you submit the final Intermediate result by the given date."),
    ("admission_process", "How will I know if I am selected?",
     ["How do I check my admission status?", "selection ka kaise pata chalega",
      "where will the result of admission be announced"],
     "Merit lists are posted on kum.edu.pk and on the university notice boards. Selected candidates "
     "also get an SMS/email. You can also check your status by logging in to the admission portal."),
    ("admission_process", "Can I change my application after submitting it?",
     ["How to edit the admission form", "form mein ghalti ho gayi", "correction in application form"],
     "Contact the admission office before the last date with your application number. Small "
     "corrections (such as marks or program preference) can be made before the deadline."),
    ("admission_process", "Does KUM offer admissions in Spring and Fall?",
     ["How many times a year are admissions offered?", "saal mein kitni dafa admission hote hain",
      "is there spring admission"],
     "Yes. KUM usually offers admissions twice a year: Fall (around July to September) and Spring "
     "(around January to February), depending on the program."),
    ("admission_process", "Is there an interview for admission?",
     ["Do I have to give an interview?", "interview hota hai kya"],
     "Some departments hold a short interview or document verification after the entry test. The "
     "department will tell shortlisted candidates the date."),

    # ---------------- eligibility
    ("eligibility", "Can pre-medical students apply for BSCS?",
     ["Can FSc pre medical students get admission in computer science?",
      "pre medical wala bscs kar sakta hai", "medical students eligible for cs"],
     "Yes. FSc Pre-Medical students can apply for BSCS, BSSE and BSIT, but must pass Mathematics "
     "deficiency courses in the first year, as required by HEC.", "BSCS"),
    ("eligibility", "Is there an age limit for admission?",
     ["What is the maximum age for BS admission?", "age limit kya hai", "umar ki had"],
     "There is no upper age limit for BS admission at KUM, as long as you meet the academic "
     "eligibility."),
    ("eligibility", "Can O-Level and A-Level students apply?",
     ["Are A level students eligible?", "o level a level wale apply kar sakte hain",
      "cambridge students admission"],
     "Yes. O-Level and A-Level students must get an equivalence certificate from IBCC and attach "
     "it to the application."),
    ("eligibility", "Can I get admission with less than 45% marks?",
     ["Is admission possible with third division?", "45 percent se kam marks hain",
      "low marks admission"],
     "No. The minimum is 45% marks in Intermediate (50% for BSCS and BSSE). Candidates below the "
     "minimum are not eligible."),
    ("eligibility", "Is lateral entry available in BS 5th semester?",
     ["Can I join BS after ADP or BSc?", "5th semester mein admission", "lateral entry criteria"],
     "Yes, in some programs. Candidates with 14 years of education (ADP, BA/BSc) and at least 50% "
     "marks in the relevant subject can apply for the 5th semester."),
    ("eligibility", "Are DAE holders eligible for BS?",
     ["Can diploma holders apply?", "DAE wale admission le sakte hain"],
     "Yes. DAE holders can apply for related programs (for example DAE Computer for BSCS/BSIT) "
     "with an IBCC equivalence certificate and the required marks."),

    # ---------------- fee
    ("fee", "Can I pay the fee in installments?",
     ["Is installment facility available?", "fee qiston mein jama ho sakti hai",
      "pay semester fee in parts"],
     "Yes. On written request, the semester tuition can be paid in two installments with the "
     "approval of the Treasurer. The admission fee must be paid in full."),
    ("fee", "Is the fee refundable?",
     ["What is the fee refund policy?", "fees wapis milti hai", "refund if I leave"],
     "KUM follows the HEC refund policy: full refund (except admission fee) if you leave before "
     "classes start or within the first 7 days, 50% within days 8 to 15, and no refund after that."),
    ("fee", "How can I pay the fee?",
     ["What is the method of fee payment?", "fees kaise jama karwayen", "fee payment process"],
     "Download the fee challan from the admission portal and pay it at any branch of the "
     "designated bank, or through online banking. Keep the paid challan copy."),
    ("fee", "Is there a fine for late fee payment?",
     ["late fee fine", "late fees par jurmana", "what if I pay fee after due date"],
     "Yes. A late fine of Rs 100 per day is charged after the due date. After the extended date, "
     "the seat may be cancelled."),
    ("fee", "Is the fee charged per semester or per year?",
     ["Do I pay fee every semester?", "fee har semester deni hoti hai"],
     "The tuition fee is charged per semester (two semesters a year). The admission fee is paid only "
     "once, at the time of admission."),
    ("fee", "Is the fee the same for evening programs?",
     ["evening shift fee", "evening program ki fees"],
     "Evening (self-supporting) programs usually have about 20% higher tuition. Ask the admission "
     "office for the exact figure for your program."),

    # ---------------- deadlines
    ("deadline", "Can I apply after the last date?",
     ["Are late applications accepted?", "last date ke baad apply ho sakta hai",
      "deadline missed what to do"],
     "Late applications are normally not accepted. Sometimes the university extends the last date. "
     "Check kum.edu.pk or call the admission office."),
    ("deadline", "When will classes start?",
     ["When does the semester start?", "classes kab shuru hongi", "start of classes"],
     "For the Spring 2027 session, classes are planned to begin on **08 March 2027** (sample date)."),
    ("deadline", "When do admissions open?",
     ["When will admissions start?", "admission kab open honge", "admission opening date"],
     "Spring 2027 online applications open on **05 January 2027** (sample date). Fall admissions "
     "usually open around July."),

    # ---------------- documents
    ("documents", "Do documents need to be attested?",
     ["attested copies required", "documents attest karwane hain", "who should attest documents"],
     "Yes. Photocopies must be attested by a gazetted officer (Grade 17 or above). Bring the originals "
     "for verification."),
    ("documents", "What if I don't have a CNIC?",
     ["I don't have an ID card", "shanakhti card nahi hai", "B-form accepted instead of CNIC"],
     "If you are under 18 and do not have a CNIC, you can submit your B-Form (Form-B) from NADRA."),
    ("documents", "Do I need to submit original documents?",
     ["original documents jama hote hain", "should I give original certificates"],
     "No. Only attested copies are submitted. Original documents are only shown during verification "
     "and returned to you immediately."),
    ("documents", "Is a domicile certificate required?",
     ["domicile zaroori hai", "admission without domicile"],
     "Yes. A domicile certificate is required for admission and for quota seats."),

    # ---------------- programs
    ("programs", "Does KUM offer MS or MPhil programs?",
     ["postgraduate programs", "MPhil admission", "ms programs available"],
     "Yes, some departments offer MS/MPhil programs (for example Computer Science, English and "
     "Mathematics). Eligibility is 16 years of education in the relevant field. Check the latest "
     "admission notice for the current list."),
    ("programs", "Is KUM recognized by HEC?",
     ["Is Kohsar University a recognized university?", "kya ye university HEC se recognized hai",
      "is degree valid"],
     "Yes. Kohsar University Murree is a public-sector university established by the Government of "
     "Punjab in 2020 and is recognized by the Higher Education Commission (HEC) of Pakistan."),
    ("programs", "What is the duration of BS programs?",
     ["How many years is the BS degree?", "BS kitne saal ka hai", "number of semesters in BS"],
     "BS programs take 4 years (8 semesters) and usually require 130 to 136 credit hours."),
    ("programs", "Are evening programs available?",
     ["evening classes", "evening shift hai kya", "second shift programs"],
     "Some programs, such as BSCS, also run in the evening shift if enough students enroll. Check "
     "the admission notice for the programs offered in the evening this session."),
    ("programs", "What is the medium of instruction?",
     ["Which language are classes taught in?", "parhai kis zuban mein hoti hai"],
     "The medium of instruction is English (except in language courses such as Urdu)."),
    ("programs", "Does KUM offer an Associate Degree (ADP)?",
     ["ADP programs", "associate degree program", "2 year degree"],
     "Associate Degree Programs are offered in some disciplines depending on the session. Ask the "
     "admission office for the current list."),

    # ---------------- scholarship
    ("scholarship", "What scholarships are available?",
     ["Which scholarships does KUM offer?", "scholarship ki facility hai", "financial aid options"],
     "Students can apply for:\n• HEC Need-Based Scholarship\n• Ehsaas / Benazir Undergraduate "
     "Scholarship\n• Punjab Educational Endowment Fund (PEEF)\n• KUM merit scholarships for top "
     "students\n• Fee concessions for orphans, special persons and siblings\nAnnouncements are made "
     "on kum.edu.pk after admission."),
    ("scholarship", "How do I apply for a need-based scholarship?",
     ["need based scholarship process", "garib talib ilm ke liye scholarship", "apply for financial assistance"],
     "After admission, fill in the need-based scholarship form when it is announced, attach income "
     "proof (salary slip or income affidavit) and utility bills, and submit it to the Financial Aid "
     "Office. Shortlisted students are interviewed."),
    ("scholarship", "Is there a merit scholarship for toppers?",
     ["position holders scholarship", "top students fee waiver", "merit based scholarship"],
     "Yes. Students with the highest GPA in each class get a merit scholarship (tuition fee "
     "waiver) every semester."),
    ("scholarship", "Are there fee concessions for orphans and special persons?",
     ["concession for disabled students", "yateem bachon ke liye riayat", "sibling discount"],
     "Yes. Orphans and special persons can apply for a tuition fee concession. Siblings studying at "
     "KUM at the same time may get a sibling discount. Apply through the Financial Aid Office."),
    ("scholarship", "Is the Ehsaas undergraduate scholarship available at KUM?",
     ["benazir scholarship", "ehsaas scholarship apply", "BISP undergraduate scholarship"],
     "Yes. KUM is a public university, so eligible students can apply for the Ehsaas/Benazir "
     "Undergraduate Scholarship on the HEC portal when it is announced. It covers tuition plus a "
     "living stipend."),

    # ---------------- hostel
    ("hostel", "Does KUM provide hostel facility?",
     ["Is a hostel available?", "hostel", "hostel ki sahulat hai", "accommodation for students"],
     "Yes, limited hostel seats are available for boys and girls. Seats are given on merit and on "
     "distance from home. Students from outside Murree get priority."),
    ("hostel", "What are the hostel charges?",
     ["How much is the hostel rent?", "hostel ka kharcha", "accommodation charges per month"],
     "Sample hostel charges: room rent about Rs 6,000 per month plus a one-time security of Rs 10,000. "
     "Mess charges are extra (about Rs 9,000 to 11,000 per month)."),
    ("hostel", "How can I apply for a hostel seat?",
     ["hostel admission process", "hostel form kahan se milega", "apply for accommodation"],
     "After you get admission, fill in the hostel form at the Hostel Office (or online if announced) "
     "with a copy of your admission letter and CNIC/B-Form. Allotment is on merit and distance."),
    ("hostel", "Is there a separate hostel for girls?",
     ["girls hostel", "larkiyon ke liye hostel", "female accommodation"],
     "Yes. There is separate, secure accommodation for female students, with a resident warden."),
    ("hostel", "Is transport facility available?",
     ["Does KUM have buses?", "transport ki sahulat", "university bus routes"],
     "University transport runs on selected routes in and around Murree. Transport charges are "
     "separate and paid per semester. Contact the Transport Office for routes."),

    # ---------------- entry test
    ("entry_test", "Is there an entry test for admission?",
     ["Do I need to pass a test?", "test dena parega", "admission test required"],
     "Yes. Most BS programs require the KUM admission test. A valid HEC USAT or NTS NAT score can "
     "be accepted instead (sample policy)."),
    ("entry_test", "What is the pattern of the entry test?",
     ["entry test syllabus", "test mein kya aata hai", "test paper pattern", "how to prepare for the test"],
     "The test has 100 multiple-choice questions in 90 minutes: English (25), Mathematics or subject "
     "knowledge (35), Analytical reasoning (25) and General knowledge (15). The syllabus follows "
     "Intermediate level."),
    ("entry_test", "Can I use an NTS or USAT score instead?",
     ["NAT score accepted", "usat result use kar sakta hun", "HAT test valid"],
     "Yes. A valid NTS NAT or HEC USAT score from the last 12 months can be submitted instead of "
     "the KUM admission test."),
    ("entry_test", "What are the passing marks for the entry test?",
     ["minimum marks in test", "test mein kitne number chahiye pass hone ke liye"],
     "You need at least 40% marks in the entry test to be included in the merit list."),
    ("entry_test", "Where is the entry test held?",
     ["test center", "test kahan hoga", "venue of entry test"],
     "The entry test is held at the KUM campus, Kashmir Point, Murree. The roll number slip shows "
     "the exact hall and time."),

    # ---------------- merit
    ("merit", "How is merit calculated?",
     ["What is the merit formula?", "merit kaise banta hai", "aggregate calculation"],
     "Sample merit formula:\n• Matric marks: 10%\n• Intermediate marks: 40%\n• Entry test: 50%\n"
     "Hafiz-e-Quran candidates get 20 extra marks on verification."),
    ("merit", "What was last year's closing merit?",
     ["last merit", "pichle saal ka merit kya tha", "closing merit of last year"],
     "Sample closing merit (aggregate) of last session:\n• BSCS: 72%\n• BSSE: 70%\n• BSIT: 64%\n"
     "• BBA: 62%\n• BS English: 60%\n• BS Mathematics: 58%\n• BS Physics: 57%\n• BS THM: 55%\n"
     "Merit changes every year."),
    ("merit", "When will the merit list be displayed?",
     ["merit list kab lagegi", "date of merit list", "first merit list"],
     "The first merit list for Spring 2027 is expected on **19 February 2027** (sample date), on "
     "kum.edu.pk and on notice boards."),
    ("merit", "Are there reserved seats or quotas?",
     ["quota seats", "sports quota", "special persons quota", "kota"],
     "Yes. Seats are reserved for special persons, sports, minorities and students from "
     "Murree and Kohsar areas, as per government policy (sample)."),
    ("merit", "Do Hafiz-e-Quran students get extra marks?",
     ["hafiz e quran marks", "hafiz ko extra number milte hain"],
     "Yes. Hafiz-e-Quran candidates get 20 extra marks in the merit after a test by the "
     "university's committee."),

    # ---------------- contact
    ("contact", "Where is the university located?",
     ["What is the address of KUM?", "university kahan hai", "campus location"],
     "Kohsar University Murree is near Kashmir Point, Murree, District Murree, Punjab. The "
     "admission office is in the Admin/Academic Block."),
    ("contact", "What are the admission office timings?",
     ["office hours", "office kab khulta hai", "when can I visit the admission office"],
     "The admission office is open Monday to Friday, 9:00 AM to 4:00 PM (sample timings)."),
    ("contact", "Is there a WhatsApp number for admission queries?",
     ["whatsapp helpline", "whatsapp par rabta"],
     "Please use the official phone 051-9269171 or email admissions@kum.edu.pk. Check kum.edu.pk "
     "for any WhatsApp helpline announced during admissions."),

    # ---------------- general
    ("general", "Is KUM co-education?",
     ["Are boys and girls in the same class?", "co education hai kya"],
     "Yes. KUM is a co-education university, with separate facilities such as girls' common rooms "
     "and hostels."),
    ("general", "Is there a dress code?",
     ["uniform", "dress code kya hai"],
     "Students are expected to wear decent, formal dress. Details are in the student handbook given "
     "at orientation."),
    ("general", "What facilities are available on campus?",
     ["library and labs", "wifi on campus", "campus facilities", "university mein kya sahulat hai"],
     "The campus has computer labs, a library, Wi-Fi, a cafeteria, a medical room, sports facilities "
     "and transport on selected routes."),
]

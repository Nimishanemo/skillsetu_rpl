"""
Occupational knowledge base for the RPL assessment tool.

Modelled on the structure of NSQF Qualification Packs (QP) and National
Occupational Standards (NOS) used by NCVET / Sector Skill Councils:

    Qualification Pack  ->  NOS units  ->  assessment questions  ->  key points (rubric)

QP codes here are illustrative (QP-XXX-NN), not official NQR codes. Swap this
file for real QP/NOS content from the National Qualification Register to
use the tool on real qualifications.

Each key point is: (weight, "keyword|keyword|...", canonical text, *paraphrases)
  - keywords are what the scorer looks for (concept terms, synonyms)
  - canonical text goes into the reference answer
  - paraphrases (incl. Hinglish) are used only by the synthetic data generator
"""

import json
from pathlib import Path


def kp(weight, keywords, text, *alts):
    return {
        "weight": weight,
        "keywords": [k.strip() for k in keywords.split("|") if k.strip()],
        "text": text,
        "alts": list(alts),
    }


def q(qid, text, *points):
    return {
        "id": qid,
        "text": text,
        "key_points": list(points),
        "reference": " ".join(p["text"] for p in points),
    }


def skill(name, nos, *aliases):
    return {"name": name, "nos": nos, "aliases": [name.lower(), *[a.lower() for a in aliases]]}


QUALIFICATION_PACKS = [
    # ------------------------------------------------------------------ ELECTRICIAN
    {
        "qp_id": "QP-ELE-01",
        "title": "Electrician Domestic",
        "sector": "Electronics & Power",
        "nsqf_level": 3,
        "description": "Installs, maintains and repairs domestic electrical wiring, fittings, "
                       "switchboards, fans and appliances while following electrical safety rules.",
        "skills": [
            skill("house wiring", 0, "domestic wiring", "concealed wiring", "conduit wiring", "casing capping", "ghar ki wiring"),
            skill("switchboard fitting", 0, "switch board", "socket fitting", "board fitting"),
            skill("MCB and DB installation", 0, "mcb", "distribution board", "db box", "rccb", "elcb"),
            skill("earthing", 1, "earth pit", "grounding", "earthing work"),
            skill("electrical safety", 1, "lockout tagout", "shock first aid", "insulated tools"),
            skill("fault finding", 2, "troubleshooting", "short circuit repair", "tripping problem"),
            skill("fan and appliance repair", 2, "ceiling fan repair", "fan winding", "capacitor change", "appliance repair"),
            skill("use of multimeter", 2, "multimeter", "megger", "line tester", "clamp meter"),
        ],
        "tools": ["line tester", "multimeter", "megger", "wire stripper", "plier", "screwdriver set", "drill machine"],
        "nos": [
            {
                "id": "ELE-N01", "title": "Install domestic wiring and fittings",
                "bridge_module": "Wiring layout, load calculation & wire sizing (16 hrs)",
                "questions": [
                    q("ELE-Q1", "How would you plan and install the wiring for a new room with lights, a fan and sockets?",
                      kp(1, "layout|load|plan|diagram|circuit", "First I prepare the wiring layout diagram and calculate the total load of all points.",
                         "I draw a plan of the switch board, fan and light points and check the total load.",
                         "pehle layout banata hu aur sab points ka load calculate karta hu."),
                      kp(1, "wire size|sq mm|gauge|conduit|casing|pvc pipe", "I select the correct wire size, 1.5 sq mm for lights and 2.5 sq mm for sockets, and run it in PVC conduit.",
                         "Proper gauge copper wire is chosen as per load and laid inside conduit pipe.",
                         "taar ka size load ke hisab se lete hai and conduit pipe me dalte hai."),
                      kp(1, "mcb|earthing|earth|megger|insulation|continuity", "Each circuit is connected through an MCB, every socket is earthed and I test continuity and insulation before giving supply.",
                         "I give earthing to the sockets, protect circuits with MCB and check with megger before switching on.",
                         "MCB lagata hu, earthing karta hu fir tester se check karke supply deta hu.")),
                    q("ELE-Q2", "What is the difference between series and parallel connection, and which one is used in house wiring?",
                      kp(1, "parallel|house|domestic", "Parallel connection is used in house wiring.",
                         "In homes all points are connected in parallel.",
                         "ghar me parallel connection hota hai."),
                      kp(1, "same voltage|full voltage|independent|separately|switch", "In parallel every appliance gets the full supply voltage and can be switched independently.",
                         "Each load gets the same voltage and works separately with its own switch."),
                      kp(1, "series|one fails|fail|divide|all go off", "In series the voltage is divided and if one load fails all the others go off.",
                         "In series connection voltage gets divided and when one bulb fuses all bulbs stop.")),
                ],
            },
            {
                "id": "ELE-N02", "title": "Follow electrical safety and first aid",
                "bridge_module": "Electrical safety, LOTO & CPR first aid (8 hrs)",
                "questions": [
                    q("ELE-Q3", "What safety precautions do you take before working on an electrical circuit?",
                      kp(1, "switch off|isolate|mcb off|lockout|tag|supply off", "I switch off and isolate the supply at the MCB and put a lockout tag.",
                         "Main supply is cut and a tag is put so nobody switches it on.",
                         "pehle main supply band karta hu aur board par tag laga deta hu."),
                      kp(1, "tester|multimeter|dead|verify|no current", "I verify the circuit is dead using a tester or multimeter.",
                         "Check with line tester that no current is present."),
                      kp(1, "gloves|rubber|insulated|ppe|shoes|mat", "I wear PPE like insulated gloves and rubber shoes and use insulated tools.",
                         "Use rubber gloves, safety shoes and tools with insulated handles.",
                         "rubber ke dastane aur joote pehenta hu.")),
                    q("ELE-Q4", "What will you do if a person gets an electric shock?",
                      kp(1, "switch off|supply|mains|touch|cut", "Immediately switch off the supply and do not touch the person directly.",
                         "First cut the main power, never touch the victim with bare hands."),
                      kp(1, "wooden|wood|dry|non conducting|stick|plastic", "Separate the person from the source using a dry wooden stick or other non-conducting object.",
                         "Use dry wood or plastic to push the person away from the wire.",
                         "sukhi lakdi se person ko wire se alag karte hai."),
                      kp(1, "cpr|first aid|ambulance|doctor|breathing|hospital", "Check breathing, give CPR or first aid and call an ambulance.",
                         "Give first aid, start CPR if not breathing and take to hospital.")),
                ],
            },
            {
                "id": "ELE-N03", "title": "Diagnose and repair electrical faults",
                "bridge_module": "Fault diagnosis with multimeter & megger (12 hrs)",
                "questions": [
                    q("ELE-Q5", "An MCB trips again and again when a room is switched on. How do you find the fault?",
                      kp(1, "disconnect|one by one|ek ek|isolate|load|appliance", "I disconnect all loads and reconnect them one by one to isolate the faulty circuit.",
                         "Remove all appliances, then switch on each point separately to find which one trips.",
                         "ek ek karke load lagake dekhta hu kaunse se trip ho raha hai."),
                      kp(1, "short circuit|insulation|megger|multimeter|earth leakage", "I check for short circuit or earth leakage using a multimeter and megger.",
                         "Insulation test with megger shows if there is a short or leakage to earth."),
                      kp(1, "overload|rating|replace|damaged", "I compare the load with the MCB rating for overload and replace the damaged wire or MCB.",
                         "If load is more than MCB rating it is overload, damaged wires are changed.")),
                    q("ELE-Q6", "How do you test a ceiling fan that is not running?",
                      kp(1, "supply|voltage|regulator", "Check the supply voltage at the switch and the regulator.",
                         "First see if power is coming through switch and regulator."),
                      kp(1, "capacitor", "Test or replace the capacitor.",
                         "Mostly the capacitor is weak so I check it and change it.",
                         "capacitor kharab ho to badal dete hai."),
                      kp(1, "winding|continuity|bearing|coil", "Check winding continuity and the bearings.",
                         "Test the coil with multimeter for continuity and see if the bearing is jammed.")),
                ],
            },
        ],
    },
    # ------------------------------------------------------------------ PLUMBER
    {
        "qp_id": "QP-PLB-01",
        "title": "Plumber General",
        "sector": "Plumbing",
        "nsqf_level": 4,
        "description": "Installs and maintains water supply and drainage pipelines, sanitary fixtures "
                       "and fittings in residential and commercial buildings, and repairs leaks.",
        "skills": [
            skill("pipe installation", 0, "pipe fitting", "pipeline work", "cpvc", "upvc", "gi pipe", "ppr pipe"),
            skill("pipe joining", 0, "solvent welding", "threading", "pipe joint"),
            skill("drainage line", 0, "drainage", "sewer line", "soil pipe", "nali"),
            skill("leak repair", 1, "leakage repair", "leak detection", "seepage"),
            skill("tap repair", 1, "faucet repair", "washer change", "tap fitting"),
            skill("pressure testing", 1, "hydro test", "pressure test"),
            skill("sanitary fitting", 2, "wc fitting", "toilet installation", "wash basin", "commode", "geyser fitting"),
            skill("water tank connection", 2, "overhead tank", "tank fitting", "motor pump fitting"),
        ],
        "tools": ["pipe wrench", "pipe cutter", "threading die", "spirit level", "pressure gauge", "teflon tape"],
        "nos": [
            {
                "id": "PLB-N01", "title": "Install water supply and drainage pipelines",
                "bridge_module": "Pipe materials, joining & drainage gradients (12 hrs)",
                "questions": [
                    q("PLB-Q1", "Explain the steps to join CPVC pipes for a hot water line.",
                      kp(1, "cut|square|deburr|chamfer|cutter", "Cut the pipe square with a pipe cutter and deburr the edge.",
                         "Pipe is cut straight with cutter and the burr is removed.",
                         "cutter se seedha kaat ke burr saaf karte hai."),
                      kp(1, "solvent|cement|primer|glue", "Apply CPVC solvent cement on the pipe and inside the fitting.",
                         "Put CPVC solution glue on both pipe and fitting."),
                      kp(1, "cure|hold|pressure test|dry|twist", "Insert with a quarter twist, hold, let it cure and then pressure test.",
                         "Push it in, hold for some seconds, leave to dry and then check with pressure.")),
                    q("PLB-Q2", "How do you decide the slope for a drainage pipe and why is it needed?",
                      kp(1, "slope|gradient|1 in 40|1 in 60|fall", "Give a slope of about 1 in 40 to 1 in 60 for the drain pipe.",
                         "Gradient is kept around 1:40 so water falls properly.",
                         "pipe ko dhalan dete hai, 1 in 40 jitna."),
                      kp(1, "flow|blockage|self cleansing|gravity|choke", "The slope gives self-cleansing flow by gravity and prevents blockage.",
                         "With proper fall waste flows by gravity and the line does not choke."),
                      kp(1, "spirit level|level|trap|vent", "Check the slope with a spirit level and provide traps and vent pipe.",
                         "Use spirit level to check and give vent pipe and trap.")),
                ],
            },
            {
                "id": "PLB-N02", "title": "Detect and repair leaks",
                "bridge_module": "Leak detection & pressure testing (8 hrs)",
                "questions": [
                    q("PLB-Q3", "How will you find a hidden leak in a concealed pipeline?",
                      kp(1, "meter|pressure gauge|close taps|drop", "Close all taps and check if the water meter or pressure gauge still shows a drop.",
                         "Shut every tap and watch the meter, if it moves there is a leak."),
                      kp(1, "damp|moisture|wet patch|seepage|thermal", "Look for damp patches and seepage on walls, use a moisture meter.",
                         "Wet spots on the wall show the leak area, moisture meter helps.",
                         "deewar pe seelan dekhte hai."),
                      kp(1, "isolate|section|pressure test|valve", "Isolate sections with valves and pressure test each section.",
                         "Close valves one section at a time and do pressure test to find the line.")),
                    q("PLB-Q4", "How do you repair a leaking tap?",
                      kp(1, "shut|valve|supply off|stop cock|angle valve", "Shut off the supply valve first.",
                         "Close the angle valve or stop cock.",
                         "pehle valve band karte hai."),
                      kp(1, "washer|cartridge|spindle|o ring", "Open the tap and replace the worn washer, O-ring or cartridge.",
                         "Change the old washer or the spindle cartridge."),
                      kp(1, "teflon|tape|reassemble|leakage", "Reassemble with teflon tape on threads and test for leakage.",
                         "Fit it back using teflon tape and open water to check.")),
                ],
            },
            {
                "id": "PLB-N03", "title": "Install sanitary fixtures",
                "bridge_module": "Sanitaryware installation & traps (8 hrs)",
                "questions": [
                    q("PLB-Q5", "What are the steps to install a western toilet (WC)?",
                      kp(1, "outlet|soil pipe|mark|align|position", "Mark the position and align the WC outlet with the soil pipe.",
                         "Place the commode so its outlet matches the soil pipe and mark the holes."),
                      kp(1, "connector|wax ring|bolts|level|seal", "Fix it with a pan connector or wax ring, bolts and check it is level.",
                         "Use rubber connector for sealing, tighten bolts and check level."),
                      kp(1, "cistern|flush|inlet|leak test", "Connect the cistern inlet and test flushing for leaks.",
                         "Connect water to flush tank, flush and check no leakage.")),
                    q("PLB-Q6", "Why is a trap (P-trap or S-trap) used in a wash basin?",
                      kp(1, "water seal", "A trap holds a water seal.",
                         "Some water always stays in the bend, called water seal."),
                      kp(1, "gas|smell|odour|insects", "The water seal stops foul gases, smell and insects coming from the drain.",
                         "It blocks bad smell and gas from sewer.",
                         "nali ki badbu andar nahi aati."),
                      kp(1, "wall|floor|p trap|s trap", "P-trap is used for wall outlet and S-trap for floor outlet.",
                         "S trap goes to floor and P trap to wall.")),
                ],
            },
        ],
    },
    # ------------------------------------------------------------------ IT HARDWARE
    {
        "qp_id": "QP-ITH-01",
        "title": "Field Technician - Computing and Peripherals",
        "sector": "Electronics & IT Hardware",
        "nsqf_level": 4,
        "description": "Assembles, installs, troubleshoots and repairs desktops, laptops, printers and "
                       "peripherals at customer sites, installs operating systems and provides service.",
        "skills": [
            skill("computer assembly", 0, "pc assembly", "desktop assembly", "motherboard", "ram installation", "smps"),
            skill("hardware troubleshooting", 0, "no display", "beep code", "hardware repair", "chip level"),
            skill("os installation", 1, "windows installation", "formatting", "linux installation", "bootable usb"),
            skill("software troubleshooting", 1, "virus removal", "driver installation", "slow laptop"),
            skill("printer repair", 1, "printer service", "toner", "cartridge refill"),
            skill("networking basics", 1, "lan cabling", "router configuration", "wifi setup"),
            skill("customer handling", 2, "customer service", "service call", "job sheet", "client handling"),
            skill("data backup", 2, "backup", "data recovery"),
        ],
        "tools": ["screwdriver kit", "antistatic wrist strap", "multimeter", "bootable pendrive", "crimping tool"],
        "nos": [
            {
                "id": "ITH-N01", "title": "Assemble and troubleshoot computer hardware",
                "bridge_module": "PC assembly, POST & beep codes (12 hrs)",
                "questions": [
                    q("ITH-Q1", "Describe how you assemble a desktop computer.",
                      kp(1, "antistatic|wrist strap|esd|static", "Take ESD precautions using an antistatic wrist strap.",
                         "Wear anti static band so static does not damage parts."),
                      kp(1, "cpu|processor|thermal paste|ram|motherboard|cooler", "Fix the CPU with thermal paste and cooler, insert RAM and mount the motherboard in the cabinet.",
                         "Install processor, apply thermal paste, put RAM sticks and fix motherboard."),
                      kp(1, "smps|power|ssd|hard disk|post|front panel", "Connect SMPS power cables, SSD or hard disk and front panel, then power on and check POST.",
                         "Connect power supply cables and storage, then start and see the POST screen.")),
                    q("ITH-Q2", "A computer gives beep sounds and no display. What will you check?",
                      kp(1, "beep code|bios|manual", "Identify the meaning of the beep code from the BIOS manual.",
                         "Count the beeps and check the BIOS beep code."),
                      kp(1, "ram|reseat|clean|eraser", "Remove, clean and reseat the RAM.",
                         "Take out RAM, clean contacts with eraser and put back.",
                         "RAM nikal ke saaf karke wapas lagate hai."),
                      kp(1, "graphics|display cable|vga|hdmi|cmos", "Check the graphics card and display cable and reset CMOS.",
                         "Check VGA or HDMI cable, graphics card, and do CMOS reset.")),
                ],
            },
            {
                "id": "ITH-N02", "title": "Install and maintain operating systems and software",
                "bridge_module": "OS deployment, drivers & performance tuning (10 hrs)",
                "questions": [
                    q("ITH-Q3", "How do you install the Windows operating system on a new laptop?",
                      kp(1, "bootable|usb|media creation|rufus|pendrive", "Create a bootable USB with the media creation tool.",
                         "Make bootable pendrive using Rufus."),
                      kp(1, "boot order|bios|uefi|partition", "Set boot order in BIOS or UEFI and create partitions.",
                         "Go to BIOS, select USB first in boot order, then make disk partitions."),
                      kp(1, "driver|update|activate|antivirus", "After installation install drivers, updates, activate Windows and antivirus.",
                         "Install all drivers and updates and put antivirus.")),
                    q("ITH-Q4", "A laptop has become very slow. How do you troubleshoot?",
                      kp(1, "task manager|startup|cpu usage|process", "Check Task Manager for high CPU usage and disable startup programs.",
                         "Open task manager, see which process is using more and stop startup apps."),
                      kp(1, "virus|malware|antivirus|scan", "Run a full malware scan with antivirus.",
                         "Scan for virus.",
                         "virus scan karte hai."),
                      kp(1, "disk space|cleanup|upgrade|ssd|ram", "Free up disk space and suggest upgrading RAM or SSD.",
                         "Do disk cleanup and if needed upgrade to SSD or more RAM.")),
                ],
            },
            {
                "id": "ITH-N03", "title": "Provide customer service and protect data",
                "bridge_module": "Customer communication & data privacy (6 hrs)",
                "questions": [
                    q("ITH-Q5", "How do you handle an angry customer whose printer is not working?",
                      kp(1, "listen|calm|polite|empathize|apologize", "Listen calmly and politely and empathize with the customer.",
                         "Stay calm, listen to the problem fully and say sorry for the trouble."),
                      kp(1, "explain|estimate|inform|how much time", "Explain the problem and give a time estimate for repair.",
                         "Tell the customer what is wrong and how much time it will take."),
                      kp(1, "job sheet|record|ticket|follow up|feedback", "Resolve the issue, record it in the job sheet and follow up for feedback.",
                         "Fix it, close the ticket and call later for feedback.")),
                    q("ITH-Q6", "What do you do to protect customer data while repairing a computer?",
                      kp(1, "consent|permission|privacy|personal files", "Take consent and never open personal files.",
                         "Do not see customer's personal photos or files without permission."),
                      kp(1, "backup", "Take a backup before repair.",
                         "Data backup is taken first."),
                      kp(1, "wipe|password|confidential|delete", "Keep passwords confidential and securely wipe data from replaced drives.",
                         "Don't save their password and erase old disk properly.")),
                ],
            },
        ],
    },
    # ------------------------------------------------------------------ AUTOMOTIVE
    {
        "qp_id": "QP-AUT-01",
        "title": "Automotive Service Technician (Light Motor Vehicle)",
        "sector": "Automotive",
        "nsqf_level": 4,
        "description": "Carries out periodic maintenance, inspection, diagnosis and repair of light "
                       "motor vehicles including engine, brakes, suspension and electricals.",
        "skills": [
            skill("periodic maintenance", 0, "car service", "vehicle servicing", "oil change", "general service"),
            skill("tyre and battery check", 0, "wheel alignment", "tyre rotation", "battery check"),
            skill("brake repair", 1, "brake pad change", "brake bleeding", "brake overhaul", "brake shoe"),
            skill("suspension repair", 1, "shock absorber", "suspension work"),
            skill("engine diagnosis", 2, "engine repair", "engine overhaul", "overheating problem", "tuning"),
            skill("obd scanning", 2, "scanner", "obd", "fault code", "diagnostic tool"),
            skill("clutch and gearbox", 2, "clutch plate", "gear box", "transmission"),
            skill("auto electrical", 2, "car wiring", "self starter", "alternator"),
        ],
        "tools": ["torque wrench", "jack", "obd scanner", "socket set", "feeler gauge", "car lift"],
        "nos": [
            {
                "id": "AUT-N01", "title": "Carry out periodic maintenance",
                "bridge_module": "Periodic maintenance schedule & fluids (8 hrs)",
                "questions": [
                    q("AUT-Q1", "What jobs are done during the periodic service of a car?",
                      kp(1, "engine oil|oil filter", "Change the engine oil and oil filter.",
                         "Engine oil and filter are replaced.",
                         "engine oil aur filter badalte hai."),
                      kp(1, "air filter|coolant|brake fluid|top up", "Check air filter, coolant and brake fluid and top up.",
                         "Clean air filter and top up coolant and brake oil."),
                      kp(1, "tyre|pressure|rotation|battery|lights", "Check tyre pressure, rotate tyres and check battery and lights.",
                         "Check air in tyres, battery and all lights.")),
                    q("AUT-Q2", "How do you check the engine oil level and quality?",
                      kp(1, "level ground|engine off|cool|wait", "Park on level ground with the engine off and cool.",
                         "Stop the engine and wait some minutes on flat ground."),
                      kp(1, "dipstick|min|max|mark", "Pull the dipstick, wipe it, reinsert and see that oil is between MIN and MAX.",
                         "Use dipstick, oil should be between the two marks."),
                      kp(1, "colour|black|sludge|viscosity|thick", "Check the colour and viscosity; change if black or sludgy.",
                         "If oil is very black or thick it needs change.",
                         "oil kala ho gaya ho to change karte hai.")),
                ],
            },
            {
                "id": "AUT-N02", "title": "Inspect and repair brake system",
                "bridge_module": "Hydraulic brake service (8 hrs)",
                "questions": [
                    q("AUT-Q3", "A customer complains of brake noise and weak braking. What will you inspect?",
                      kp(1, "pad|shoe|lining|wear", "Inspect brake pads or shoes for wear.",
                         "Check the brake lining thickness.",
                         "brake pad ghis gaye hai kya dekhte hai."),
                      kp(1, "disc|rotor|drum|scoring", "Check the disc or drum for scoring.",
                         "See if rotor has lines or damage."),
                      kp(1, "fluid|leak|bleed|air", "Check brake fluid level and leaks and bleed air from the system.",
                         "Check oil leak in brake line and remove air by bleeding.")),
                    q("AUT-Q4", "Explain the procedure of bleeding brakes.",
                      kp(1, "master cylinder|reservoir|fill", "Fill the master cylinder reservoir with brake fluid.",
                         "Top up brake oil in master cylinder."),
                      kp(1, "farthest|bleed screw|nipple|pedal|press", "Start from the farthest wheel, open the bleed screw while a helper presses the pedal.",
                         "Begin at the wheel far from master cylinder, open nipple while pedal is pressed."),
                      kp(1, "bubble|tighten|top up|firm", "Repeat until fluid is bubble-free, tighten, top up and check the pedal is firm.",
                         "Do till no air bubbles come, close nipple and check pedal is hard.")),
                ],
            },
            {
                "id": "AUT-N03", "title": "Diagnose engine faults",
                "bridge_module": "Engine cooling & OBD diagnostics (10 hrs)",
                "questions": [
                    q("AUT-Q5", "The engine is overheating. How do you diagnose it?",
                      kp(1, "coolant|radiator|leak|cap", "Check coolant level, leaks and the radiator cap.",
                         "See if coolant is low or leaking from radiator.",
                         "coolant kam to nahi, leakage dekhte hai."),
                      kp(1, "thermostat|water pump", "Test the thermostat and water pump.",
                         "Thermostat stuck or water pump fault can cause it."),
                      kp(1, "fan|clogged|blocked|fins", "Check the radiator fan and whether the radiator is clogged.",
                         "Fan not working or radiator fins blocked.")),
                    q("AUT-Q6", "How do you use an OBD scanner on a vehicle?",
                      kp(1, "obd port|connect|ignition on|dlc", "Connect the scanner to the OBD port and turn the ignition on.",
                         "Plug scanner in DLC socket under dashboard with key on."),
                      kp(1, "fault code|dtc|live data|read", "Read the DTC fault codes and live data.",
                         "See the error codes and sensor live data."),
                      kp(1, "clear|erase|road test|verify", "After repair clear the codes and do a road test to verify.",
                         "Erase codes after fixing and take a test drive.")),
                ],
            },
        ],
    },
    # ------------------------------------------------------------------ WELDER
    {
        "qp_id": "QP-WLD-01",
        "title": "Welder (Shielded Metal Arc Welding)",
        "sector": "Capital Goods",
        "nsqf_level": 4,
        "description": "Prepares joints and performs manual metal arc welding of steel structures and "
                       "components, inspects weld quality and follows welding safety practices.",
        "skills": [
            skill("arc welding", 1, "smaw", "stick welding", "manual metal arc", "mma welding", "electric welding"),
            skill("mig welding", 1, "co2 welding", "gmaw"),
            skill("gas cutting", 0, "oxy acetylene", "gas welding", "cutting torch"),
            skill("joint preparation", 0, "edge preparation", "bevelling", "grinding", "fit up", "tack welding"),
            skill("structural fabrication", 0, "fabrication", "steel structure", "gate grill work", "shed work"),
            skill("weld inspection", 2, "dye penetrant", "weld testing", "ndt"),
            skill("welding safety", 2, "welding helmet", "fume extraction"),
        ],
        "tools": ["welding machine", "angle grinder", "chipping hammer", "welding gauge", "clamps", "electrode oven"],
        "nos": [
            {
                "id": "WLD-N01", "title": "Prepare joints and select consumables",
                "bridge_module": "Joint design, electrode & current selection (8 hrs)",
                "questions": [
                    q("WLD-Q1", "How do you prepare a joint before arc welding?",
                      kp(1, "clean|rust|oil|wire brush|grinder", "Clean rust, oil and paint from the joint with a wire brush or grinder.",
                         "Grind the surface to remove rust and dirt.",
                         "grinder se jang saaf karte hai."),
                      kp(1, "bevel|edge|root gap|v groove", "Do edge preparation like a V bevel and keep the correct root gap.",
                         "Make bevel on thick plates and leave gap at root."),
                      kp(1, "tack|fit up|clamp|align", "Fit up and align with clamps and tack weld.",
                         "Clamp the pieces in line and put tack welds.")),
                    q("WLD-Q2", "How do you select the electrode and welding current?",
                      kp(1, "electrode|e6013|e7018|base metal|material", "Choose the electrode type, like E6013 or E7018, as per the base metal.",
                         "Electrode is selected according to the material being welded."),
                      kp(1, "diameter|thickness|size", "Select the electrode diameter as per plate thickness.",
                         "Thicker plate needs bigger size rod.",
                         "plate moti ho to bada rod lete hai."),
                      kp(1, "current|ampere|amps|polarity|ac|dc", "Set current around 40 amps per mm of diameter and the correct polarity.",
                         "Ampere is set as per rod size and AC or DC polarity is chosen.")),
                ],
            },
            {
                "id": "WLD-N02", "title": "Perform SMAW welding",
                "bridge_module": "Arc control & defect prevention (12 hrs)",
                "questions": [
                    q("WLD-Q3", "What are common welding defects and their causes?",
                      kp(1, "porosity|moisture|blow hole|gas", "Porosity or blow holes caused by moisture and contamination.",
                         "Blow holes come from wet electrodes or dirty metal."),
                      kp(1, "undercut|current|angle", "Undercut caused by high current or wrong electrode angle.",
                         "Too much current makes undercut on the edges."),
                      kp(1, "fusion|penetration|slag inclusion|spatter", "Lack of fusion, incomplete penetration and slag inclusion from low current or poor cleaning.",
                         "Slag trapped inside and not proper penetration when current is low.")),
                    q("WLD-Q4", "Explain how to maintain proper arc length and travel speed.",
                      kp(1, "arc length|diameter|equal", "Keep the arc length about equal to the electrode diameter.",
                         "Gap between rod and job should be same as rod diameter."),
                      kp(1, "travel speed|uniform|bead|steady", "Move at a steady travel speed to get a uniform bead.",
                         "Same speed throughout so bead is even.",
                         "ek jaisi speed se chalate hai."),
                      kp(1, "angle|degree|70|80", "Hold the electrode at 70 to 80 degrees.",
                         "Rod is kept at about 75 degree angle.")),
                ],
            },
            {
                "id": "WLD-N03", "title": "Ensure safety and inspect welds",
                "bridge_module": "Welding safety & weld inspection (6 hrs)",
                "questions": [
                    q("WLD-Q5", "What PPE is needed for welding?",
                      kp(1, "helmet|shield|filter|glass|shade", "A welding helmet or shield with the proper filter glass.",
                         "Face shield with dark glass."),
                      kp(1, "gloves|leather|apron|shoes", "Leather gloves, apron and safety shoes.",
                         "Leather hand gloves, apron and boots.",
                         "chamde ke dastane aur apron."),
                      kp(1, "ventilation|fume|extinguisher|fire", "Good ventilation or fume extraction and a fire extinguisher nearby.",
                         "Exhaust for fumes and keep fire extinguisher.")),
                    q("WLD-Q6", "How do you inspect a finished weld?",
                      kp(1, "visual|crack|bead|profile", "Visual inspection of bead profile and cracks.",
                         "Look at the bead shape and see any crack."),
                      kp(1, "slag|gauge|size|chipping hammer", "Remove slag with a chipping hammer and check size with a weld gauge.",
                         "Chip off slag and measure with gauge."),
                      kp(1, "dye penetrant|bend test|ndt|radiography|ultrasonic", "Use dye penetrant, bend test or other NDT methods.",
                         "Do DP test or bend test or X-ray.")),
                ],
            },
        ],
    },
    # ------------------------------------------------------------------ SEWING
    {
        "qp_id": "QP-SEW-01",
        "title": "Sewing Machine Operator",
        "sector": "Apparel, Made-ups & Home Furnishing",
        "nsqf_level": 4,
        "description": "Operates industrial single needle lockstitch and overlock machines to stitch "
                       "garment components to specification, and maintains quality and machine upkeep.",
        "skills": [
            skill("machine threading", 0, "threading", "bobbin winding", "machine setting"),
            skill("single needle lockstitch", 1, "snls", "lockstitch machine", "single needle"),
            skill("overlock machine", 1, "overlock", "serger", "edge finishing"),
            skill("garment stitching", 1, "stitching", "tailoring", "shirt stitching", "blouse stitching", "silai"),
            skill("pattern cutting", 1, "cutting", "kataai"),
            skill("quality checking", 2, "quality check", "checking", "measurement check"),
            skill("machine maintenance", 2, "oiling", "machine cleaning"),
        ],
        "tools": ["industrial sewing machine", "overlock machine", "scissors", "measuring tape", "seam ripper"],
        "nos": [
            {
                "id": "SEW-N01", "title": "Set up the sewing machine",
                "bridge_module": "Machine threading, tension & needle selection (6 hrs)",
                "questions": [
                    q("SEW-Q1", "How do you thread a single needle lockstitch machine and set it up?",
                      kp(1, "guide|tension disc|take up lever|needle", "Pass the thread through the guides, tension discs and take-up lever to the needle.",
                         "Thread goes from guides through tension and take up lever into the needle eye.",
                         "dhaga guide aur tension se leke sui me dalte hai."),
                      kp(1, "bobbin|bobbin case|wind", "Wind the bobbin and insert it in the bobbin case.",
                         "Fill bobbin and put it in bobbin case."),
                      kp(1, "needle size|fabric|stitch length|spi", "Choose needle size as per fabric and set stitch length.",
                         "Set SPI and use correct needle for the cloth.")),
                    q("SEW-Q2", "Stitches are skipping. What will you check?",
                      kp(1, "needle|bent|blunt|wrong", "Check if the needle is bent, blunt or wrongly inserted.",
                         "Needle may be bent or put wrong way.",
                         "sui tedhi to nahi dekhte hai."),
                      kp(1, "threading|tension", "Check the threading and thread tension.",
                         "Rethread the machine and adjust tension."),
                      kp(1, "timing|hook|fabric", "Check hook timing and that the needle suits the fabric.",
                         "Hook timing may be off.")),
                ],
            },
            {
                "id": "SEW-N02", "title": "Perform stitching operations",
                "bridge_module": "Seam construction & machine types (10 hrs)",
                "questions": [
                    q("SEW-Q3", "How do you sew a straight seam with the proper seam allowance?",
                      kp(1, "seam allowance|guide|mark|1 cm", "Mark the seam allowance or use a seam guide.",
                         "Keep 1 cm allowance using the guide on the plate."),
                      kp(1, "backtack|reverse|lock", "Backtack at the start and end of the seam.",
                         "Do reverse stitch at both ends to lock.",
                         "shuru aur end me ulta silai karte hai."),
                      kp(1, "pull|guide|speed|steady", "Guide the fabric without pulling, at a steady speed.",
                         "Do not pull the cloth, just guide it at even speed.")),
                    q("SEW-Q4", "What is the difference between lockstitch and overlock and where are they used?",
                      kp(1, "lockstitch|two threads|interlock|seam", "Lockstitch uses two threads that interlock and is used for main seams.",
                         "In lockstitch needle and bobbin thread lock together for joining seams."),
                      kp(1, "overlock|edge|fray", "Overlock finishes raw edges and stops fraying.",
                         "Overlock is for edge finishing so cloth does not open."),
                      kp(1, "knife|trim|3 thread|4 thread|looper", "Overlock uses 3 to 5 threads with loopers and a knife trims the edge.",
                         "It has loopers and a knife that cuts extra cloth.")),
                ],
            },
            {
                "id": "SEW-N03", "title": "Maintain quality and machine upkeep",
                "bridge_module": "Garment QC & machine care (6 hrs)",
                "questions": [
                    q("SEW-Q5", "How do you check the quality of a stitched garment?",
                      kp(1, "measurement|measure|spec|size chart", "Check measurements against the spec sheet.",
                         "Measure the garment and match with size chart."),
                      kp(1, "pucker|skip|broken|uneven", "Look for stitch defects like puckering, skipped or broken stitches.",
                         "See if stitches are uneven or cloth is puckered."),
                      kp(1, "trim|stain|record|defect", "Check thread trimming and stains and record the defects.",
                         "Cut loose threads, check stains and note defects.")),
                    q("SEW-Q6", "What daily maintenance do you do on your sewing machine?",
                      kp(1, "clean|lint|dust|feed dog", "Clean lint and dust from the feed dog and bobbin area.",
                         "Remove dust below the feed dog.",
                         "machine ki safai karte hai."),
                      kp(1, "oil|oiling", "Oil the machine at the marked points.",
                         "Put oil daily."),
                      kp(1, "belt|mechanic|report", "Check the needle and belt and report problems to the mechanic.",
                         "If belt is loose inform mechanic.")),
                ],
            },
        ],
    },
    # ------------------------------------------------------------------ SOLAR
    {
        "qp_id": "QP-SOL-01",
        "title": "Solar PV Installer",
        "sector": "Green Jobs",
        "nsqf_level": 4,
        "description": "Surveys sites, installs, commissions and maintains rooftop solar photovoltaic "
                       "systems including panels, mounting structures, inverters and wiring.",
        "skills": [
            skill("site survey", 0, "shadow analysis", "rooftop survey", "load assessment"),
            skill("system sizing", 0, "solar sizing", "kw calculation"),
            skill("solar panel installation", 1, "panel mounting", "module installation", "mounting structure", "rooftop solar"),
            skill("dc wiring", 1, "mc4 connector", "string wiring", "dcdb", "solar cable"),
            skill("inverter installation", 1, "inverter", "on grid inverter", "off grid", "battery bank"),
            skill("earthing and lightning arrester", 1, "lightning arrester", "earthing", "spd"),
            skill("commissioning", 2, "net metering", "net meter", "testing and commissioning"),
            skill("solar maintenance", 2, "panel cleaning", "solar o&m", "preventive maintenance"),
        ],
        "tools": ["multimeter", "clamp meter", "solar pathfinder", "mc4 crimper", "torque wrench", "megger"],
        "nos": [
            {
                "id": "SOL-N01", "title": "Conduct site survey and system sizing",
                "bridge_module": "Shadow analysis & PV sizing (8 hrs)",
                "questions": [
                    q("SOL-Q1", "What do you check during the site survey for a rooftop solar system?",
                      kp(1, "shadow|shade|obstruction", "Do shadow analysis for trees, buildings and other obstructions.",
                         "See that no shade falls on the roof area.",
                         "chhat par chhaya to nahi aati dekhte hai."),
                      kp(1, "south|orientation|tilt|latitude", "Check south-facing orientation and tilt about equal to latitude.",
                         "Panels should face south with tilt same as latitude."),
                      kp(1, "roof|strength|area|load|bill", "Check roof strength, shadow-free area and the electricity bill and load.",
                         "Check the roof is strong, area available and monthly bill.")),
                    q("SOL-Q2", "How do you size a rooftop solar system for a home?",
                      kp(1, "units|kwh|bill|consumption", "Find monthly units consumption in kWh from the electricity bill.",
                         "See how many units are used per month from bill.",
                         "bill se mahine ke unit dekhte hai."),
                      kp(1, "4 units|per day|generation|1 kw", "1 kW generates about 4 units per day.",
                         "One kilowatt gives roughly 4 units daily."),
                      kp(1, "panel|inverter|capacity|area", "Decide the number of panels, inverter capacity and roof area of about 10 sq m per kW.",
                         "Then select panels, inverter size and check area needed.")),
                ],
            },
            {
                "id": "SOL-N02", "title": "Install solar PV system",
                "bridge_module": "Structure, module & DC string installation (12 hrs)",
                "questions": [
                    q("SOL-Q3", "Explain the steps to install solar panels on a rooftop.",
                      kp(1, "structure|mounting|anchor|bolts|tilt", "Fix the mounting structure with anchor bolts at the correct tilt.",
                         "Install the structure on roof using anchor fasteners."),
                      kp(1, "panel|clamp|module", "Mount the panels on the structure with clamps.",
                         "Modules are fixed with mid and end clamps.",
                         "panel ko clamp se kaste hai."),
                      kp(1, "mc4|string|series|dc cable|dcdb|inverter", "Connect the panels in strings with MC4 connectors and run DC cable through the DCDB to the inverter.",
                         "Wire panels in series using MC4 and connect to inverter through DCDB.")),
                    q("SOL-Q4", "Why are earthing and a lightning arrester important in a solar installation?",
                      kp(1, "shock|leakage|safety", "Earthing protects people from shock due to leakage current.",
                         "It gives safety from current leakage."),
                      kp(1, "lightning|arrester|surge|spd", "The lightning arrester protects the system from lightning surges.",
                         "LA and SPD save equipment from lightning and surges.",
                         "bijli girne se bachata hai."),
                      kp(1, "earth pit|separate|dc|ac", "Separate earth pits are made for DC, AC and the lightning arrester.",
                         "Three separate earth pits for AC side, DC side and LA.")),
                ],
            },
            {
                "id": "SOL-N03", "title": "Commission and maintain solar PV system",
                "bridge_module": "Commissioning tests & O&M (8 hrs)",
                "questions": [
                    q("SOL-Q5", "How do you commission a grid-tied solar system?",
                      kp(1, "polarity|open circuit|voc|voltage", "Check string polarity and open circuit voltage.",
                         "Measure Voc of each string and confirm polarity."),
                      kp(1, "insulation|earth resistance|megger", "Test insulation resistance and earth resistance.",
                         "Do megger test and check earth resistance."),
                      kp(1, "sequence|net meter|monitor|switch on", "Switch on in sequence, DC then AC, verify the net meter and monitor output.",
                         "Turn on DC side then AC side, check net meter and monitoring.")),
                    q("SOL-Q6", "What preventive maintenance is done on a solar plant?",
                      kp(1, "clean|dust|water|cloth", "Clean the panels with water and a soft cloth.",
                         "Wash dust from modules.",
                         "panel ko paani se saaf karte hai."),
                      kp(1, "connection|loose|hot spot|cable", "Check connections and cables for looseness and hot spots.",
                         "Tighten loose connections and look for hot spots."),
                      kp(1, "inverter|log|generation|monitor", "Check the inverter logs and monitor generation.",
                         "Check inverter display and daily generation.")),
                ],
            },
        ],
    },
]


# ---------------------------------------------------------------------- helpers
def qp_by_id():
    return {qp["qp_id"]: qp for qp in QUALIFICATION_PACKS}


def all_questions():
    """Flat dict question_id -> question with qp/nos context attached."""
    out = {}
    for qp in QUALIFICATION_PACKS:
        for nos in qp["nos"]:
            for qu in nos["questions"]:
                out[qu["id"]] = {**qu, "qp_id": qp["qp_id"], "nos_id": nos["id"]}
    return out


def export_json(path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(QUALIFICATION_PACKS, indent=2, ensure_ascii=False), encoding="utf-8")
    return path

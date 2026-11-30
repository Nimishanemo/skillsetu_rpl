"""Demo candidates used by the CLI demo and the web app."""

SAMPLE_CANDIDATES = {
    "Ramesh - electrician (Hinglish, strong)": {
        "profile": "Mera naam Ramesh hai, Nagpur se hu. 9 saal se bijli mistri ka kaam kar raha hu with a "
                   "local contractor. House wiring, conduit wiring, MCB aur DB box lagana, earthing ka kaam. "
                   "Fan repair aur capacitor change bhi karta hu. Multimeter and megger use karna aata hai.",
        "answers": {
            "ELE-Q1": "Pehle room ka layout banata hu aur sab points ka load nikalta hu. Light ke liye 1.5 sq mm "
                      "aur socket ke liye 2.5 sq mm wire, PVC conduit me. Har circuit MCB se, sockets ko earthing "
                      "deta hu, fir megger se insulation test karke supply on.",
            "ELE-Q2": "Ghar me parallel connection hota hai kyunki har appliance ko full voltage milta hai aur alag "
                      "switch se chalta hai. Series me voltage divide hota hai aur ek bulb fuse to sab band.",
            "ELE-Q3": "Main MCB off karke tag lagata hu, tester se check karta hu ki line dead hai, rubber gloves "
                      "aur insulated tools use karta hu.",
            "ELE-Q4": "Turant supply band karo, person ko haath se mat chhuo. Sukhi lakdi se alag karo. Saans check "
                      "karke CPR do aur ambulance bulao.",
            "ELE-Q5": "Sab load hata ke ek ek karke lagata hu, jis point pe trip ho wahan megger se short circuit ya "
                      "earth leakage check karta hu. Overload ho to MCB rating dekhta hu.",
            "ELE-Q6": "Switch aur regulator pe supply check, phir capacitor test karta hu, winding ki continuity aur "
                      "bearing dekhta hu.",
        },
    },
    "Sunita - tailor (partial knowledge)": {
        "profile": "I am Sunita from Surat. I have 4 years experience in an export house as a tailor. I do "
                   "stitching on single needle machine and overlock. Bobbin winding and threading I know.",
        "answers": {
            "SEW-Q1": "Thread goes through the guides and tension discs to the needle. Bobbin is filled and put in.",
            "SEW-Q2": "Needle may be bent.",
            "SEW-Q3": "I keep 1 cm seam allowance with the guide and do reverse stitch at both ends.",
            "SEW-Q4": "Lockstitch is for joining seams with two threads. Overlock is for edges.",
            "SEW-Q5": "I check the stitching.",
            "SEW-Q6": "I clean the machine.",
        },
    },
    "Imran - solar helper (weak answers)": {
        "profile": "Imran, Jaipur. 1 year helper with solar vendor, rooftop solar panel mounting and panel "
                   "cleaning. Earlier I did some house wiring.",
        "answers": {
            "SOL-Q1": "We see the roof.",
            "SOL-Q2": "Depends on the customer.",
            "SOL-Q3": "Fix the structure and put the panels with clamps.",
            "SOL-Q4": "It is for safety.",
            "SOL-Q5": "Switch on the inverter.",
            "SOL-Q6": "Clean the panels with water.",
        },
    },
}

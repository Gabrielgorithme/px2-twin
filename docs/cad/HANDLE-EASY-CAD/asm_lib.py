"""HANDLE-EASY-CAD, the assembly: HANDLE-CAD-ASM's own helpers (mate, face, moved ...) on this task's folder, with the parts' short names read from the open assembly."""
exec(open(r"C:/PX2work/wt2/w3/docs/cad/HANDLE-EASY-CAD/lib.py").read())
state["asm_root"], state["asm_save"] = ROOT, False
state["hn"] = {"bow": "HandleBowPiece-1", "pinA0": "HandlePinShort-1", "short": "HandleLinkShort-1", "pinA": "HandlePinShort-2", "pinB0": "HandlePinLong-1", "longL": "HandleLinkLong-1", "longR": "HandleLinkLong-2", "pinB": "HandlePinLong-2",
               "boneR": "HandleBoneRight-1", "boneL": "HandleBoneLeft-1", "woodM": "HandleWoodMiddle-1", "key": "HandleKey-1", "crank": "4x16 Dowel-1", "lpin": "6x20 Dowel M4 Tapped-1", "lever": "HandleLever-1", "spF": "HandleSpring-1", "spR": "HandleSpring-2"} | (state.get("easy_hn") or {})
exec(open(r"C:/PX2work/wt2/w3/docs/cad/HANDLE-CAD-ASM/asm_mates.py").read().replace("C:/PX2work/wt2/w2/", "C:/PX2work/wt2/w3/"))

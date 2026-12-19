"""Built-in body chip "Survivor" (internal design notes): the game's survivor body
NPC_Fe (only referenced, nothing copied), its three skins as AltUI's Mod_SkinTable rows and its head shapes Head_1 / Head_2."""
CHIP = "AltUISurvivor"                                   # no BodyAltUI_ / Body_ prefix: never one of the converted chips
MESH = "/Game/Project/Character/Npc/Body/NPC_Fe.NPC_Fe"
# material slots both bodies have; their order differs (Female: Torso, Mouth, Eyes, Eyelashes, EyeBlend, MouthTrans;
# NPC_Fe: Torso, Mouth, Eyelashes, Eyes) - materials go over by name
SLOTS = ["Female_Torso", "Female_Mouth", "Female_Eyes", "Female_Eyelashes"]
SKIN_DIR = "/Game/Project/Character/Npc/Skin/"
NORMAL = "/Game/Project/Character/Jodi/Body/Skin/skin_2_n.skin_2_n"
SKINS = [("Erika", "ACErika_d"), ("Camdyn", "Camdyn_d"), ("Juniper", "Juniper_d")]   # (caption, texture)
SKIN_ROWS = [CHIP + "_" + c for c, _ in SKINS]
HEAD_MORPHS = ["Head_1", "Head_2"]

import os, sys, re

ws = '/home/wxm/GOG Games/Mount Blade Warband/game/mod_source/Dickplomacy_2026_source'
target = '/home/wxm/GOG Games/Mount Blade Warband/game/Modules/Dickplomacy Reloaded2026'

print("=== Starting 2026 Module System Full Reconstruction ===")

# 1. Load header_operations
with open(f'{ws}/header_operations.py') as f:
    text = f.read()
ops = re.findall(r'([a-zA-Z0-9_]+)\s*=\s*([0-9]+)', text)
op_dict = {}
for k, v in ops:
    if int(v) not in op_dict:
        op_dict[int(v)] = k

# 2. Load symbols
variables = []
with open(f'{target}/variables.txt') as f:
    variables = [l.strip() for l in f if l.strip()]

qstrings = []
with open(f'{target}/quick_strings.txt') as f:
    for l in f:
        p = l.strip().split(None, 1)
        if len(p) == 2: qstrings.append(p[1])
        elif p: qstrings.append(p[0])

strings = []
with open(f'{target}/strings.txt') as f:
    lines = [l.strip() for l in f if l.strip()]
for l in lines[2:]:
    strings.append(l.split()[0])

def get_id_list(fp, prefix):
    names = []
    with open(fp) as f:
        for l in f:
            p = l.strip().split()
            if p and p[0].startswith(prefix):
                names.append(p[0])
    return names

troops = get_id_list(f'{target}/troops.txt', 'trp_')
items = get_id_list(f'{target}/item_kinds1.txt', 'itm_')
factions = get_id_list(f'{target}/factions.txt', 'fac_')
parties = get_id_list(f'{target}/parties.txt', 'p_')
scenes = get_id_list(f'{target}/scenes.txt', 'scn_')
scene_props = get_id_list(f'{target}/scene_props.txt', 'spr_')
meshes = get_id_list(f'{target}/meshes.txt', 'mesh_')
presentations = get_id_list(f'{target}/presentations.txt', 'prsnt_')
menus = get_id_list(f'{target}/menus.txt', 'menu_')

# Party templates
party_templates = []
with open(f'{target}/party_templates.txt') as f:
    lines = [l.strip() for l in f if l.strip()]
for l in lines[2:]:
    p = l.split()
    if p and p[0].startswith('pt_'):
        party_templates.append(p[0])

scripts = []
with open(f'{target}/scripts.txt') as f:
    sl = [x.strip() for x in f if x.strip()]
for idx in range(2, len(sl), 2):
    scripts.append('script_' + sl[idx].split()[0])

print(f"Symbols loaded: {len(variables)} vars, {len(troops)} troops, {len(items)} items, {len(scripts)} scripts, {len(presentations)} presentations.")

def decode_operand(val_int):
    if val_int < 0:
        return str(val_int)
    tag = (val_int >> 56) & 0xff
    idx = val_int & 0x00ffffffffffffff
    if tag == 0x01: return f'reg{idx}'
    if tag == 0x02:
        v_name = variables[idx] if idx < len(variables) else f'var_{idx}'
        return f'${v_name}'
    if tag == 0x03:
        s_name = strings[idx] if idx < len(strings) else f'str_{idx}'
        return f'\"{s_name}\"'
    if tag == 0x04: return f'\"{items[idx]}\"' if idx < len(items) else f'itm_{idx}'
    if tag == 0x05: return f'\"{troops[idx]}\"' if idx < len(troops) else f'trp_{idx}'
    if tag == 0x06: return f'\"{factions[idx]}\"' if idx < len(factions) else f'fac_{idx}'
    if tag == 0x08: return f'\"{party_templates[idx]}\"' if idx < len(party_templates) else f'pt_{idx}'
    if tag == 0x09: return f'\"{parties[idx]}\"' if idx < len(parties) else f'p_{idx}'
    if tag == 0x0a: return f'\"{scenes[idx]}\"' if idx < len(scenes) else f'scn_{idx}'
    if tag == 0x0c: return f'\"{menus[idx]}\"' if idx < len(menus) else f'menu_{idx}'
    if tag == 0x0d: return f'\"{scripts[idx]}\"' if idx < len(scripts) else f'script_{idx}'
    if tag == 0x0f: return f'\"{scene_props[idx]}\"' if idx < len(scene_props) else f'spr_{idx}'
    if tag == 0x11: return f'\":local_{idx}\"'
    if tag == 0x14: return f'\"{meshes[idx]}\"' if idx < len(meshes) else f'mesh_{idx}'
    if tag == 0x15: return f'\"{presentations[idx]}\"' if idx < len(presentations) else f'prsnt_{idx}'
    if tag == 0x16:
        s_val = qstrings[idx] if idx < len(qstrings) else f'qstr_{idx}'
        s_val = s_val.replace('\\', '\\\\').replace('\"', '\\\"').replace('\n', '\\n')
        return f'\"@{s_val}\"'
    return str(val_int)

def decompile_statement_block(tokens):
    idx = 0
    statements = []
    while idx < len(tokens):
        raw_op = int(tokens[idx])
        num_args = int(tokens[idx+1])
        args = tokens[idx+2 : idx+2+num_args]
        idx += 2 + num_args
        
        flags = []
        if raw_op & 0x80000000:
            flags.append('neg')
            raw_op &= ~0x80000000
        if raw_op & 0x40000000:
            flags.append('this_or_next')
            raw_op &= ~0x40000000
        
        op_name = op_dict.get(raw_op, f'op_{raw_op}')
        if flags:
            op_name = '|'.join(flags) + '|' + op_name
            
        decoded_args = [decode_operand(int(a)) for a in args]
        if decoded_args:
            stmt = f'({op_name}, ' + ', '.join(decoded_args) + ')'
        else:
            stmt = f'({op_name})'
        statements.append(stmt)
    return statements

print("Decompiler engine initialized successfully!")

# 3. Reconstruct New Scripts
print("Reconstructing new scripts from 2026...")
# Get existing script names in base
base_scripts_file = f'{ws}/_build_output/scripts.txt'
base_script_names = set()
if os.path.exists(base_scripts_file):
    with open(base_scripts_file) as f:
        bl = [x.strip() for x in f if x.strip()]
    for i in range(2, len(bl), 2):
        base_script_names.add(bl[i].split()[0])

new_scripts_code = []
with open(f'{target}/scripts.txt') as f:
    slines = f.readlines()

count_new_scripts = 0
for idx in range(2, len(slines), 2):
    sname = slines[idx].split()[0]
    if sname not in base_script_names:
        body = slines[idx+1].strip().split()
        tokens = body[1:]
        stmts = decompile_statement_block(tokens)
        
        script_code = f'  ("{sname}", [\n'
        for stmt in stmts:
            script_code += f'    {stmt},\n'
        script_code += '  ]),\n'
        new_scripts_code.append(script_code)
        count_new_scripts += 1

print(f"Generated {count_new_scripts} new scripts!")

with open(f'{ws}/scripts_2026_addon.py', 'w') as f:
    f.write('from header_common import *\n')
    f.write('from header_operations import *\n')
    f.write('from module_constants import *\n\n')
    f.write('scripts = [\n')
    for sc in new_scripts_code:
        f.write(sc)
    f.write(']\n\n')
    f.write('def modmerge(var_set):\n')
    f.write('    var_set["scripts"].extend(scripts)\n')

print("Saved scripts_2026_addon.py")

# 4. Reconstruct New Presentations
print("Reconstructing new presentations from 2026...")
base_pres_file = f'{ws}/_build_output/presentations.txt'
base_pres_names = set()
if os.path.exists(base_pres_file):
    with open(base_pres_file) as f:
        pl = [x.strip() for x in f if x.strip()]
    for l in pl[2:]:
        p = l.split()
        if p and p[0].startswith('prsnt_'):
            base_pres_names.add(p[0][6:])

new_pres_code = []
with open(f'{target}/presentations.txt') as f:
    pcontent = f.read()

# Presentations in presentations.txt have format:
# prsnt_name flags mesh num_triggers
# trigger1_time num_ops ...
p_entries = re.split(r'\n(?=prsnt_)', pcontent)
count_new_pres = 0
for entry in p_entries:
    lines = [l.strip() for l in entry.splitlines() if l.strip()]
    if not lines or not lines[0].startswith('prsnt_'): continue
    header = lines[0].split()
    pname = header[0][6:]
    pflags = header[1]
    pmesh = header[2]
    num_triggers = int(header[3]) if len(header) > 3 else 0
    
    if pname not in base_pres_names:
        pres_str = f'  ("{pname}", {pflags}, {pmesh}, [\n'
        t_idx = 1
        while t_idx < len(lines):
            t_line = lines[t_idx].split()
            if not t_line: 
                t_idx += 1
                continue
            t_event = t_line[0]
            tokens = t_line[2:]
            stmts = decompile_statement_block(tokens)
            pres_str += f'    ({t_event}, [\n'
            for s in stmts:
                pres_str += f'      {s},\n'
            pres_str += f'    ]),\n'
            t_idx += 1
        pres_str += '  ]),\n'
        new_pres_code.append(pres_str)
        count_new_pres += 1

print(f"Generated {count_new_pres} new presentations!")

with open(f'{ws}/presentations_2026_addon.py', 'w') as f:
    f.write('from header_common import *\n')
    f.write('from header_presentations import *\n')
    f.write('from header_operations import *\n')
    f.write('from module_constants import *\n\n')
    f.write('presentations = [\n')
    for pc in new_pres_code:
        f.write(pc)
    f.write(']\n\n')
    f.write('def modmerge(var_set):\n')
    f.write('    var_set["presentations"].extend(presentations)\n')

print("Saved presentations_2026_addon.py")

# 5. Reconstruct New Troops
print("Reconstructing new troops from 2026...")
base_troops_file = f'{ws}/_build_output/troops.txt'
base_troop_names = set()
if os.path.exists(base_troops_file):
    with open(base_troops_file) as f:
        for l in f:
            if l.strip().startswith('trp_'):
                base_troop_names.add(l.strip().split()[0])

new_troops_code = []
with open(f'{target}/troops.txt') as f:
    tlines = f.readlines()

idx = 2
count_new_troops = 0
while idx < len(tlines):
    line = tlines[idx].strip()
    if line.startswith('trp_'):
        header = line.split()
        tid = header[0][4:]
        tname = header[1]
        tplural = header[2]
        tflags = header[4]
        tscenery = header[5]
        tfaction = header[7]
        
        # next line: items
        inv_line = tlines[idx+1].strip().split()
        items_list = []
        for i in range(0, len(inv_line), 2):
            item_no = int(inv_line[i])
            if item_no >= 0 and item_no < len(items):
                items_list.append(f'\"{items[item_no]}\"')
        
        # next line: attributes
        attr_line = tlines[idx+2].strip().split()
        s_str, s_agi, s_int, s_cha, s_lvl = attr_line[:5]
        
        # next line: proficiencies
        wp_line = tlines[idx+3].strip().split()
        wp_val = wp_line[0] if wp_line else '100'
        
        # next line: skills
        # next line: facecodes
        face_line = tlines[idx+5].strip().split()
        face1 = face_line[0] if len(face_line) > 0 else '0'
        face2 = face_line[1] if len(face_line) > 1 else '0'
        
        if ('trp_' + tid) not in base_troop_names:
            t_str = f'  [\"{tid}\", \"{tname}\", \"{tplural}\", {tflags}, {tscenery}, 0, \"fac_{factions[int(tfaction)][4:] if int(tfaction)<len(factions) else tfaction}\", [{", ".join(items_list)}], def_attrib|level({s_lvl}), wp({wp_val}), 0, {face1}, {face2}],\n'
            new_troops_code.append(t_str)
            count_new_troops += 1
        idx += 6
    else:
        idx += 1

print(f"Generated {count_new_troops} new troops!")

with open(f'{ws}/troops_2026_addon.py', 'w') as f:
    f.write('from header_common import *\n')
    f.write('from header_troops import *\n')
    f.write('from header_skills import *\n')
    f.write('from module_troops import wp, def_attrib, level\n\n')
    f.write('troops = [\n')
    for tc in new_troops_code:
        f.write(tc)
    f.write(']\n\n')
    f.write('def modmerge(var_set):\n')
    f.write('    var_set["troops"].extend(troops)\n')

print("Saved troops_2026_addon.py")

# 6. Hook these addon modules into modmerger_options.py
with open(f'{ws}/modmerger_options.py') as f:
    mo_text = f.read()

for addon in ['scripts_2026_addon', 'presentations_2026_addon', 'troops_2026_addon']:
    if addon not in mo_text:
        mo_text = mo_text.replace('\"c3\",', f'\"c3\",\n\t\"{addon}\",')

with open(f'{ws}/modmerger_options.py', 'w') as f:
    f.write(mo_text)

print("modmerger_options.py updated with 2026 addon modules!")

# 7. Add missing meshes in module_meshes.py
with open(f'{ws}/module_meshes.py') as f:
    mm_text = f.read()

missing_meshes = '''
  ("inventory_window", 0, "inventory_window_b", 0, 0, 0, 0, 0, 0, 1, 1, 1),
  ("inventory_slot", 0, "inventory_slot", 0, 0, 0, 0, 0, 0, 1, 1, 1),
  ("checkbox_lock_on", 0, "checkbox_lock_on", 0, 0, 0, 0, 0, 0, 1, 1, 1),
  ("checkbox_lock_off", 0, "checkbox_lock_off", 0, 0, 0, 0, 0, 0, 1, 1, 1),
'''
if "checkbox_lock_on" not in mm_text:
    mm_text = mm_text.replace('("wood_table", 0, "wood_table", 0, 0, 0, 0, 0, 0, 1, 1, 1),', '("wood_table", 0, "wood_table", 0, 0, 0, 0, 0, 0, 1, 1, 1),\n' + missing_meshes)
    with open(f'{ws}/module_meshes.py', 'w') as f:
        f.write(mm_text)
    print("Added 4 missing inventory meshes to module_meshes.py!")

# 8. Add ip_custom_troop_tree in module_info_pages.py
with open(f'{ws}/module_info_pages.py') as f:
    mip_text = f.read()

if "ip_custom_troop_tree" not in mip_text:
    custom_ip = '  ("custom_troop_tree", "Feature: Custom Troop Tree", "Define your kingdom\'s entire troop tree from scratch or start from a preset and fine-tune it to your taste. Reworked from the original version with fewer bugs and a faster flow.\\n\\nPresets (8): the 3 classic trees, a high-tier custom tree (Calradion), and 4 sets based on the native faction trees. Preview a branch before confirming. Unlike before, you can change your tree as many times as you want during a campaign.\\n\\nImport/Export (12 slots): 8 native trees (the 6 kingdoms plus Calradian and Falcon) and 4 free slots for your own builds. With WSE, trees are saved outside the savegame and can be shared between campaigns; without WSE it works 100% natively but sharing between saves is not possible.\\n\\nTroop Editor: edit each troop like your own character. Override troop class, apply weapon modifiers, flip gender per branch (children inherit it, so mixed-gender trees are possible), and use an extended proficiency range without native caps.\\n\\nBudget: Balanced, Boosted (1.5x), Cheater (3x), or Auto on import (derived from equipment). Higher-tier costs clamp lower tiers. When you save, tick Update Troops to refresh your garrisons and parties instantly without touching other lords. Castle reinforcements, town/castle guards and villages recruit from your custom tree.\\n\\nHow to start: it opens automatically when you become king (new or ongoing game, after naming your kingdom). Afterwards, reopen it anytime from your capital\'s Center Manage menu."),\n'
    mip_text = mip_text.replace('info_pages = [', 'info_pages = [\n' + custom_ip)
    with open(f'{ws}/module_info_pages.py', 'w') as f:
        f.write(mip_text)
    print("Added ip_custom_troop_tree to module_info_pages.py!")

print("=== Reconstruction Execution Complete! ===")

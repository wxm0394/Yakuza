import os, sys, re

ws = '/home/wxm/GOG Games/Mount Blade Warband/game/mod_source/Dickplomacy_2026_source'
target = '/home/wxm/GOG Games/Mount Blade Warband/game/Modules/Dickplomacy Reloaded2026'

print("=== Starting 2026 Module System Full Native Decompilation ===")

# 1. Load header_operations & define canonical opcodes
with open(f'{ws}/header_operations.py') as f:
    text = f.read()

ops = re.findall(r'([a-zA-Z0-9_]+)\s*=\s*([0-9]+)', text)
op_dict = {}
for k, v in ops:
    val = int(v)
    if val not in op_dict:
        op_dict[val] = k

canonical_ops = {
    3: 'try_end',
    4: 'try_begin',
    5: 'else_try',
    6: 'try_for_range',
    7: 'try_for_range_backwards',
    11: 'try_for_parties',
    12: 'try_for_agents',
    100: 'store_script_param_1',
    101: 'store_script_param_2',
    102: 'store_script_param',
    2133: 'assign',
    2147483678: 'this_or_next|eq',
    2147483679: 'neg|eq',
    2147483680: 'neg|gt',
    2147483681: 'neg|ge',
    2147483682: 'neg|lt',
    2147483683: 'neg|le',
}
op_dict.update(canonical_ops)

# 2. Load all symbol tables from target 2026 runtime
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
            for p in l.strip().split():
                if p.startswith(prefix):
                    names.append(p)
                    break
    return names

troops = get_id_list(f'{target}/troops.txt', 'trp_')
items = get_id_list(f'{target}/item_kinds1.txt', 'itm_')
factions = get_id_list(f'{target}/factions.txt', 'fac_')

parties = []
with open(f'{target}/parties.txt') as f:
    for l in f:
        for tok in l.strip().split():
            if tok.startswith('p_'):
                parties.append(tok)
                break

scenes = get_id_list(f'{target}/scenes.txt', 'scn_')
scene_props = get_id_list(f'{target}/scene_props.txt', 'spr_')
meshes = get_id_list(f'{target}/meshes.txt', 'mesh_')
presentations = get_id_list(f'{target}/presentations.txt', 'prsnt_')
menus = get_id_list(f'{target}/menus.txt', 'menu_')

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

animations = []
if os.path.exists(f'{target}/actions.txt'):
    with open(f'{target}/actions.txt') as f:
        al = [x.strip() for x in f if x.strip()]
    for l in al[2:]:
        p = l.split()
        if p and p[0].startswith('anim_'):
            animations.append(p[0])

print(f"Loaded symbols: {len(variables)} vars, {len(troops)} troops, {len(items)} items, {len(parties)} parties, {len(scenes)} scenes, {len(scripts)} scripts, {len(presentations)} presentations.")

def decode_operand(val_int):
    if val_int < 0:
        return str(val_int)
    tag = (val_int >> 56) & 0xff
    idx = val_int & 0x00ffffffffffffff
    if tag == 0x01: return f'reg{idx}'
    if tag == 0x02:
        v_name = variables[idx] if idx < len(variables) else f'var_{idx}'
        return f'"${v_name}"'
    if tag == 0x03:
        s_name = strings[idx] if idx < len(strings) else f'str_{idx}'
        return f'"{s_name}"'
    if tag == 0x04: return f'"{items[idx]}"' if idx < len(items) else f'"itm_{idx}"'
    if tag == 0x05: return f'"{troops[idx]}"' if idx < len(troops) else f'"trp_{idx}"'
    if tag == 0x06: return f'"{factions[idx]}"' if idx < len(factions) else f'"fac_{idx}"'
    if tag == 0x08: return f'\"{party_templates[idx]}\"' if idx < len(party_templates) else f'\"pt_{idx}\"'
    if tag == 0x09: return f'\"{parties[idx]}\"' if idx < len(parties) else f'\"p_{idx}\"'
    if tag == 0x0a: return f'\"{scenes[idx]}\"' if idx < len(scenes) else f'\"scn_{idx}\"'
    if tag == 0x0c: return f'\"{menus[idx]}\"' if idx < len(menus) else f'\"menu_{idx}\"'
    if tag == 0x0d: return f'\"{scripts[idx]}\"' if idx < len(scripts) else f'\"script_{idx}\"'
    if tag == 0x0f: return f'\"{scene_props[idx]}\"' if idx < len(scene_props) else f'\"spr_{idx}\"'
    if tag == 0x11: return f'\":local_{idx}\"'
    if tag == 0x14: return f'\"{meshes[idx]}\"' if idx < len(meshes) else f'\"mesh_{idx}\"'
    if tag == 0x15: return f'\"{presentations[idx]}\"' if idx < len(presentations) else f'\"prsnt_{idx}\"'
    if tag == 0x16:
        s_val = qstrings[idx] if idx < len(qstrings) else f'qstr_{idx}'
        s_val = s_val.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n')
        return f'"@{s_val}"'
    if tag == 0x19: return f'"{animations[idx]}"' if idx < len(animations) else f'"anim_{idx}"'
    return str(val_int)

def decompile_statement_block(tokens, indent='    '):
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
        
        op_name = op_dict.get(raw_op, f'{raw_op}')
        if flags:
            op_name = '|'.join(flags) + '|' + op_name
            
        decoded_args = [decode_operand(int(a)) for a in args]
        if decoded_args:
            stmt = f'({op_name}, ' + ', '.join(decoded_args) + ')'
        else:
            stmt = f'({op_name})'
        statements.append(f'{indent}{stmt},')
    return statements

# 4. Generate d2026_scripts.py
print("\n--- Generating d2026_scripts.py ---")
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
        stmts = decompile_statement_block(tokens, indent='    ')
        
        sc = f'  ("{sname}", [\n'
        sc += '\n'.join(stmts) + '\n'
        sc += '  ]),\n'
        new_scripts_code.append(sc)
        count_new_scripts += 1

print(f"Decompiled {count_new_scripts} new scripts!")

with open(f'{ws}/d2026_scripts.py', 'w') as f:
    f.write('from header_common import *\n')
    f.write('from header_operations import *\n')
    f.write('from module_constants import *\n\n')
    f.write('scripts = [\n')
    for sc in new_scripts_code:
        f.write(sc)
    f.write(']\n\n')
    f.write('def modmerge(var_set):\n')
    f.write('    var_set["scripts"].extend(scripts)\n')

print("Saved d2026_scripts.py")

# 5. Generate d2026_presentations.py
print("\n--- Generating d2026_presentations.py ---")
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

p_entries = re.split(r'\n(?=prsnt_)', pcontent)
count_new_pres = 0
for entry in p_entries:
    lines = [l.strip() for l in entry.splitlines() if l.strip()]
    if not lines or not lines[0].startswith('prsnt_'): continue
    header = lines[0].split()
    pname = header[0][6:]
    pflags = header[1]
    pmesh = header[2]
    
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
            stmts = decompile_statement_block(tokens, indent='      ')
            pres_str += f'    ({t_event}, [\n'
            pres_str += '\n'.join(stmts) + '\n'
            pres_str += f'    ]),\n'
            t_idx += 1
        pres_str += '  ]),\n'
        new_pres_code.append(pres_str)
        count_new_pres += 1

print(f"Decompiled {count_new_pres} new presentations!")

with open(f'{ws}/d2026_presentations.py', 'w') as f:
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

print("Saved d2026_presentations.py")

# 6. Generate d2026_troops.py (with topological ordering)
print("\n--- Generating d2026_troops.py ---")
base_troops_file = f'{ws}/_build_output/troops.txt'
base_troop_names = set()
if os.path.exists(base_troops_file):
    with open(base_troops_file) as f:
        for l in f:
            if l.strip().startswith('trp_'):
                base_troop_names.add(l.strip().split()[0])

new_troops_dict = {}
with open(f'{target}/troops.txt') as f:
    tlines = f.readlines()

target_troop_ids = []
idx = 2
while idx < len(tlines):
    line = tlines[idx].strip()
    if line.startswith('trp_'):
        header = line.split()
        full_tid = header[0]
        tid = full_tid[4:]
        target_troop_ids.append(full_tid)
        tname = header[1]
        tplural = header[2]
        tflags = header[4]
        tscenery = header[5]
        tfaction = header[7]
        
        inv_line = tlines[idx+1].strip().split()
        items_list = []
        for i in range(0, len(inv_line), 2):
            item_no = int(inv_line[i])
            if item_no >= 0 and item_no < len(items):
                items_list.append(f'\"{items[item_no]}\"')
        
        attr_line = tlines[idx+2].strip().split()
        s_str, s_agi, s_int, s_cha, s_lvl = attr_line[:5]
        
        wp_line = tlines[idx+3].strip().split()
        wp_val = wp_line[0] if wp_line else '100'
        
        face_line = tlines[idx+5].strip().split()
        face1 = face_line[0] if len(face_line) > 0 else '0'
        face2 = face_line[1] if len(face_line) > 1 else '0'
        
        fac_ref = f'\"fac_{factions[int(tfaction)][4:]}\"' if int(tfaction) < len(factions) else tfaction
        if full_tid not in base_troop_names:
            t_code = f'  [\"{tid}\", \"{tname}\", \"{tplural}\", {tflags}, {tscenery}, 0, {fac_ref}, [{", ".join(items_list)}], def_attrib|level({s_lvl}), wp({wp_val}), 0, {face1}, {face2}]'
            new_troops_dict[full_tid] = t_code
        idx += 6
    else:
        idx += 1

print(f"Decompiled {len(new_troops_dict)} new troops!")

with open(f'{ws}/d2026_troops.py', 'w') as f:
    f.write('from header_common import *\n')
    f.write('from header_troops import *\n')
    f.write('from header_skills import *\n')
    f.write('from module_troops import wp, def_attrib, level\n\n')
    f.write('new_troops = {\n')
    for tid, t_code in new_troops_dict.items():
        f.write(f'  "{tid}": {t_code},\n')
    f.write('}\n\n')
    f.write(f'target_troop_ids = {repr(target_troop_ids)}\n\n')
    f.write('''def modmerge(var_set):
    orig_troops = var_set["troops"]
    curr_id_map = {("trp_" + t[0]): idx for idx, t in enumerate(orig_troops)}
    
    curr_idx = -1
    for full_tid in target_troop_ids:
        if full_tid in curr_id_map:
            curr_idx = curr_id_map[full_tid]
        elif full_tid in new_troops:
            troop_obj = new_troops[full_tid]
            curr_idx += 1
            orig_troops.insert(curr_idx, troop_obj)
            for k, v in curr_id_map.items():
                if v >= curr_idx:
                    curr_id_map[k] = v + 1
            curr_id_map[full_tid] = curr_idx
''')

print("Saved d2026_troops.py")

# 7. Generate d2026_scenes.py (with topological ordering)
print("\n--- Generating d2026_scenes.py ---")
base_scenes_file = f'{ws}/_build_output/scenes.txt'
base_scene_names = set()
if os.path.exists(base_scenes_file):
    with open(base_scenes_file) as f:
        for l in f:
            if l.strip().startswith('scn_'):
                base_scene_names.add(l.strip().split()[0])

with open(f'{target}/scenes.txt') as f:
    s_content = f.read()

s_entries = s_content.split('scn_')[1:]
new_scenes_dict = {}
target_scene_ids = []

for entry in s_entries:
    lines = [l.strip() for l in entry.splitlines() if l.strip()]
    if not lines: continue
    header = lines[0].split()
    s_id = header[0]
    full_sid = 'scn_' + s_id
    target_scene_ids.append(full_sid)
    s_flags = header[2]
    s_mesh = header[3]
    s_body = header[4]
    min_x, min_y, max_x, max_y, water_level = header[5:10]
    terrain_code = header[10] if len(header) > 10 else "0"
    outer_terrain = lines[3] if len(lines) > 3 else "outer_terrain_plain"
    
    if full_sid not in base_scene_names:
        scene_code = f'  ("{s_id}", {s_flags}, "{s_mesh}", "{s_body}", ({min_x}, {min_y}), ({max_x}, {max_y}), {water_level}, "{terrain_code}", [], [], "{outer_terrain}")'
        new_scenes_dict[full_sid] = scene_code

print(f"Decompiled {len(new_scenes_dict)} new scenes!")

with open(f'{ws}/d2026_scenes.py', 'w') as f:
    f.write('from header_common import *\n')
    f.write('from header_scenes import *\n')
    f.write('from module_constants import *\n\n')
    f.write('new_scenes = {\n')
    for sid, sc_code in new_scenes_dict.items():
        f.write(f'  "{sid}": {sc_code},\n')
    f.write('}\n\n')
    f.write(f'target_scene_ids = {repr(target_scene_ids)}\n\n')
    f.write('''def modmerge(var_set):
    orig_scenes = var_set["scenes"]
    curr_id_map = {("scn_" + s[0]): idx for idx, s in enumerate(orig_scenes)}
    
    curr_idx = -1
    for full_sid in target_scene_ids:
        if full_sid in curr_id_map:
            curr_idx = curr_id_map[full_sid]
        elif full_sid in new_scenes:
            scene_obj = new_scenes[full_sid]
            curr_idx += 1
            orig_scenes.insert(curr_idx, scene_obj)
            for k, v in curr_id_map.items():
                if v >= curr_idx:
                    curr_id_map[k] = v + 1
            curr_id_map[full_sid] = curr_idx
''')

print("Saved d2026_scenes.py")

# 8. Generate d2026_parties.py
print("\n--- Generating d2026_parties.py ---")
base_parties_file = f'{ws}/_build_output/parties.txt'
base_party_names = set()
if os.path.exists(base_parties_file):
    with open(base_parties_file) as f:
        for l in f:
            for tok in l.strip().split():
                if tok.startswith('p_'):
                    base_party_names.add(tok)
                    break

with open(f'{target}/parties.txt') as f:
    plines = [l.strip() for l in f if l.strip()]

new_parties_code = []
i = 2
while i < len(plines):
    if plines[i].startswith('1 ') or plines[i].startswith('2 ') or plines[i].startswith('0 '):
        p_toks = plines[i].split()
        full_pid = p_toks[3]
        pid = full_pid[2:]
        pname = p_toks[4]
        flags = p_toks[5]
        menu = p_toks[6]
        pt = p_toks[7]
        fac = p_toks[8]
        p_x = p_toks[14]
        p_y = p_toks[15]
        angle = plines[i+1].split()[0] if i+1 < len(plines) else '0'
        
        if full_pid not in base_party_names:
            fac_ref = f'"fac_{factions[int(fac)][4:]}"' if int(fac) < len(factions) else fac
            p_code = f'  ("{pid}", "{pname}", {flags}, {menu}, {pt}, {fac_ref}, 0, 0, 0, ({p_x}, {p_y}), [], {angle}),\n'
            new_parties_code.append(p_code)
        i += 2
    else:
        i += 1

print(f"Decompiled {len(new_parties_code)} new parties!")

with open(f'{ws}/d2026_parties.py', 'w') as f:
    f.write('from header_common import *\n')
    f.write('from header_parties import *\n')
    f.write('from module_constants import *\n\n')
    f.write('parties = [\n')
    for pc in new_parties_code:
        f.write(pc)
    f.write(']\n\n')
    f.write('def modmerge(var_set):\n')
    f.write('    var_set["parties"].extend(parties)\n')

print("Saved d2026_parties.py")

# 9. Generate d2026_party_templates.py
print("\n--- Generating d2026_party_templates.py ---")
base_pt_file = f'{ws}/_build_output/party_templates.txt'
base_pt_names = set()
if os.path.exists(base_pt_file):
    with open(base_pt_file) as f:
        for l in f:
            p = l.strip().split()
            if p and p[0].startswith('pt_'):
                base_pt_names.add(p[0])

new_pts_code = []
with open(f'{target}/party_templates.txt') as f:
    pt_lines = [l.strip() for l in f if l.strip()][2:]

for line in pt_lines:
    parts = line.split()
    full_ptid = parts[0]
    ptid = full_ptid[3:]
    ptname = parts[1]
    flags = parts[2]
    menu = parts[3]
    fac = parts[4]
    pers = parts[5]
    
    members = []
    m_idx = 6
    while m_idx < len(parts):
        troop_no = int(parts[m_idx])
        if troop_no == -1: break
        t_min = parts[m_idx+1]
        t_max = parts[m_idx+2]
        t_flags = parts[m_idx+3] if m_idx+3 < len(parts) else '0'
        t_id = troops[troop_no] if troop_no < len(troops) else f'trp_{troop_no}'
        members.append(f'("{t_id}", {t_min}, {t_max}, {t_flags})')
        m_idx += 4
        
    if full_ptid not in base_pt_names:
        fac_ref = f'"fac_{factions[int(fac)][4:]}"' if int(fac) < len(factions) else fac
        pt_code = f'  ("{ptid}", "{ptname}", {flags}, {menu}, {fac_ref}, {pers}, [{", ".join(members)}]),\n'
        new_pts_code.append(pt_code)

print(f"Decompiled {len(new_pts_code)} new party templates!")

with open(f'{ws}/d2026_party_templates.py', 'w') as f:
    f.write('from header_common import *\n')
    f.write('from header_parties import *\n')
    f.write('from module_constants import *\n\n')
    f.write('party_templates = [\n')
    for pt in new_pts_code:
        f.write(pt)
    f.write(']\n\n')
    f.write('def modmerge(var_set):\n')
    f.write('    var_set["party_templates"].extend(party_templates)\n')

print("Saved d2026_party_templates.py")

# 10. Generate d2026_game_menus.py
print("\n--- Generating d2026_game_menus.py ---")
base_menus_file = f'{ws}/_build_output/menus.txt'
base_menu_names = set()
if os.path.exists(base_menus_file):
    with open(base_menus_file) as f:
        for l in f:
            if l.strip().startswith('menu_'):
                base_menu_names.add(l.strip().split()[0][5:])

with open(f'{target}/menus.txt') as f:
    m_content = f.read()

m_entries = m_content.split('\nmenu_')[1:]
new_menus_code = []

for entry in m_entries:
    lines = [l.strip() for l in entry.splitlines() if l.strip()]
    if not lines: continue
    header = lines[0].split()
    mid = header[0]
    mflags = header[1]
    mtext = header[2].replace('_', ' ')
    mmesh = header[3]
    num_ops = int(header[4])
    op_tokens = header[5 : 5+num_ops]
    
    if mid not in base_menu_names:
        menu_stmts = decompile_statement_block(op_tokens, indent='    ')
        
        options_code = []
        for oline in lines[1:]:
            if not oline.startswith('mno_'): continue
            oparts = oline.split()
            moid = oparts[0][4:]
            cond_count = int(oparts[1])
            cond_tokens = oparts[2 : 2+cond_count]
            curr = 2 + cond_count
            motext = oparts[curr].replace('_', ' ')
            curr += 1
            conseq_count = int(oparts[curr])
            conseq_tokens = oparts[curr+1 : curr+1+conseq_count]
            curr += 1 + conseq_count
            door_name = oparts[curr] if curr < len(oparts) else '.'
            
            c_stmts = decompile_statement_block(cond_tokens, indent='        ')
            cq_stmts = decompile_statement_block(conseq_tokens, indent='        ')
            
            opt_str = f'    ("{moid}", [\n'
            if c_stmts: opt_str += '\n'.join(c_stmts) + '\n'
            opt_str += f'      ], "{motext}", [\n'
            if cq_stmts: opt_str += '\n'.join(cq_stmts) + '\n'
            opt_str += f'      ]),\n'
            options_code.append(opt_str)
            
        m_code = f'  ("{mid}", {mflags},\n   "{mtext}",\n   "{mmesh}",\n   [\n'
        if menu_stmts: m_code += '\n'.join(menu_stmts) + '\n'
        m_code += '   ],\n   [\n'
        for opt in options_code:
            m_code += opt
        m_code += '   ]\n  ),\n'
        new_menus_code.append(m_code)

print(f"Decompiled {len(new_menus_code)} new game menus!")

with open(f'{ws}/d2026_game_menus.py', 'w') as f:
    f.write('from header_common import *\n')
    f.write('from header_game_menus import *\n')
    f.write('from header_operations import *\n')
    f.write('from module_constants import *\n\n')
    f.write('game_menus = [\n')
    for mc in new_menus_code:
        f.write(mc)
    f.write(']\n\n')
    f.write('def modmerge(var_set):\n')
    f.write('    var_set["game_menus"].extend(game_menus)\n')

print("Saved d2026_game_menus.py")

# 11. Generate d2026_dialogs.py
print("\n--- Generating d2026_dialogs.py ---")
base_dialog_file = f'{ws}/_build_output/conversation.txt'
base_dialog_ids = set()
if os.path.exists(base_dialog_file):
    with open(base_dialog_file) as f:
        for l in f:
            if l.startswith('dlga_'):
                base_dialog_ids.add(l.split()[0])

new_dialogs_code = []
with open(f'{target}/conversation.txt') as f:
    d_lines = [l.strip() for l in f if l.strip().startswith('dlga_')]

for dline in d_lines:
    parts = dline.split()
    dlga_id = parts[0]
    states = dlga_id[5:].split(':')
    start_state = states[0]
    partner_no = int(parts[1])
    partner_ref = troops[partner_no] if partner_no < len(troops) and partner_no >= 0 else ('anyone' if partner_no == -1 else f'trp_{partner_no}')
    
    num_conds = int(parts[2])
    cond_tokens = parts[3 : 3+num_conds]
    curr = 3 + num_conds
    dtext = parts[curr].replace('_', ' ')
    curr += 1
    end_state = parts[curr]
    curr += 1
    num_conseq = int(parts[curr])
    conseq_tokens = parts[curr+1 : curr+1+num_conseq]
    
    if dlga_id not in base_dialog_ids:
        c_stmts = decompile_statement_block(cond_tokens, indent='      ')
        cq_stmts = decompile_statement_block(conseq_tokens, indent='      ')
        
        d_str = f'  ["{partner_ref}", "{start_state}", [\n'
        if c_stmts: d_str += '\n'.join(c_stmts) + '\n'
        d_str += f'    ], "{dtext}", "{end_state}", [\n'
        if cq_stmts: d_str += '\n'.join(cq_stmts) + '\n'
        d_str += f'    ]],\n'
        new_dialogs_code.append(d_str)

print(f"Decompiled {len(new_dialogs_code)} new dialogs!")

with open(f'{ws}/d2026_dialogs.py', 'w') as f:
    f.write('from header_common import *\n')
    f.write('from header_dialogs import *\n')
    f.write('from header_operations import *\n')
    f.write('from module_constants import *\n\n')
    f.write('dialogs = [\n')
    for dc in new_dialogs_code:
        f.write(dc)
    f.write(']\n\n')
    f.write('def modmerge(var_set):\n')
    f.write('    var_set["dialogs"].extend(dialogs)\n')

print("Saved d2026_dialogs.py")

# 12. Register d2026 into modmerger_options.py
print("\n--- Updating modmerger_options.py ---")
with open(f'{ws}/modmerger_options.py') as f:
    mo_text = f.read()

mo_text = mo_text.replace('\t"troops_2026_addon",\n', '')
mo_text = mo_text.replace('\t"presentations_2026_addon",\n', '')
mo_text = mo_text.replace('\t"scripts_2026_addon",\n', '')

if '"d2026"' not in mo_text:
    mo_text = mo_text.replace('"c3",', '"c3",\n\t"d2026",')

with open(f'{ws}/modmerger_options.py', 'w') as f:
    f.write(mo_text)

print("modmerger_options.py updated with 'd2026'!")
print("\n=== Reconstruction Code Generation Completed Successfully! ===")

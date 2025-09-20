from atypes.tpack import packages, checkers

def b_and(args):
    assert len(args) > 0
    return all(args)

def b_or(args):
    assert len(args) > 0
    return any(args)

def b_not(args):
    assert len(args) == 1
    return not args[0]

b_op = {
    'AND[': b_and,
    'OR[': b_or,
    'NOT[': b_not
}

def calc_statement(s, globc):
    s = s.strip()
    if s[:4] == 'AND[' or s[:3] == 'OR[' or s[:4] == 'NOT[':
        args = []
        op = s[:3] if s[0] == 'O' else s[:4]
        ni = 3 if s[0] == 'O' else 4
        ns = s
        while True:
            ns = ns[ni:].lstrip()
            arg, ni = calc_statement(ns, globc)
            args.append(arg)
            if ni >= len(ns):
                break
            ni += 1
        return b_op[op](args), len(s)
    else:
        ap_flag = False
        for j in range(len(s)):
            if s[j] == ']' and not ap_flag:
                return check_command(s[:j], globc), j + 1
            if s[j] == '`':
                ap_flag = not ap_flag
        return check_command(s, globc), len(s)

def check_command(cmd, globc):
    cmd = cmd.strip()
    cname, args, types = get_args(cmd, globc)
    arg_types = checkers.funcs[cname]["types"]
    assert len(args) == len(arg_types)
    for i in range(len(args)):
        if types[i] == 'string':
            if arg_types[i] != 'string':
                args[i] = packages[arg_types[i]]["conv"].conv(args[i])
        else:
            if arg_types == 'string':
                args[i] = packages[types[i]]["conv"].string(args[i])
            else: 
                assert types[i] == arg_types[i], f'Wrong argument type'
    return checkers.funcs[cname]['func'](*args)

def execute_command(cmd, globc):
    pname, fline = cmd.strip().split('.', maxsplit=1)
    assert pname in globc, f"Parameter `${pname}` wasn't defined"
    ptype = globc[pname]['type']
    cname, args, types = get_args(fline, globc)
    arg_types = packages[ptype]["mod"].funcs[cname]["types"]
    assert len(args) == len(arg_types)
    for i in range(len(args)):
        if types[i] == 'string':
            if arg_types[i] != 'string':
                args[i] = packages[arg_types[i]]["conv"].conv(args[i])
        else:
            if arg_types == 'string':
                args[i] = packages[types[i]]["conv"].string(args[i])
            else:    
                assert types[i] == arg_types[i], f'Wrong argument type'
    
    func = packages[ptype]["mod"].funcs[cname]["func"]
    new_v = func(globc[pname]['value'], *args)
    globc[pname]['value'] = new_v

def read_while(string, i, stop_list):
    result = ''
    
    while string[i] not in stop_list:
        result += string[i]
        i += 1
    i += 1
    return result, i

def get_args(cmd, globc):
    cmd = cmd.strip()
    name = ''
    i = 0
    while cmd[i] != '(':
        name += cmd[i]
        i += 1
    
    args = []
    types = []
    i += 1
    while i < len(cmd):
        if cmd[i] == '`':
            i += 1
            arg, i = read_while(cmd, i, ['`'])
            args.append(arg)
            types.append('string')
        elif cmd[i] == '$':
            i += 1
            pname, i = read_while(cmd, i, [' ', ',', ')'])
            assert pname in globc, f"Parameter `${pname}` wasn't defined"
            args.append(globc[pname]['value'])
            types.append(globc[pname]['type'])
        elif cmd[i].isalnum() or cmd[i] in ('_', '-'):
            arg, i = read_while(cmd, i, [' ', ',', ')'])
            args.append(arg)
            types.append('string')
        elif cmd[i] == ']':
            break
        else:
            i += 1
    
    return name, args, types

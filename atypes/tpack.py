import atypes.number.mod as numm
import atypes.number.conv as numc

import atypes.bool.mod as boolm
import atypes.bool.conv as boolc

import atypes.check.checkers as check

packages = {
    "number": {
        "mod": numm,
        "conv": numc
    },
    "bool": {
        "mod": boolm,
        "conv": boolc
    },
}

checkers = check
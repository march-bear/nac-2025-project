import time
from deepface import DeepFace

ems = {
    'angry': 0,
    'disgust': 1,
    'fear': 2,
    'happy': 3,
    'neutral': 4,
    'sad': 5,
    'surprise': 6
}

inds = {
    0: 'angry',
    1: 'disgust',
    2: 'fear',
    3: 'happy',
    4: 'neutral',
    5: 'sad',
    6: 'surprise'
}

def calc_dom_params(new, ni, nj):
    count = len(new[ni:nj])
    summa = [sum([d[i] for d in new[ni:nj]]) for i in range(7)]

    dom_ind = summa.index(max(summa))

    dom_em = inds[dom_ind]
    dom_count = sum([1 if new[ni:nj][i].index(max(new[ni:nj][i])) == dom_ind else 0 for i in range(count)])
    dom_sh = dom_count / count

    return dom_em, dom_count, dom_sh


def update_glob(new, globc: dict):
    count = len(new)
    summa = [sum([d[i] for d in new]) for i in range(7)]
    mean = [s / count for s in summa]

    q_count = int(count / 4)

    i = 0
    j = count
    dom_em, dom_count, dom_sh = calc_dom_params(new, i, j)
    globc['em-1cs']['value'] = dom_em
    globc['em-1cs-count']['value'] = dom_count
    globc['em-1cs-sh']['value'] = dom_sh

    i = 0
    j = q_count
    dom_em, dom_count, dom_sh = calc_dom_params(new, i, j)
    globc['em-1cs-1']['value'] = dom_em
    globc['em-1cs-1-count']['value'] = dom_count
    globc['em-1cs-1-sh']['value'] = dom_sh

    i = j
    j = 2 * q_count
    dom_em, dom_count, dom_sh = calc_dom_params(new, i, j)
    globc['em-1cs-2']['value'] = dom_em
    globc['em-1cs-2-count']['value'] = dom_count
    globc['em-1cs-2-sh']['value'] = dom_sh

    i = j
    j = 3 * q_count
    dom_em, dom_count, dom_sh = calc_dom_params(new, i, j)
    globc['em-1cs-3']['value'] = dom_em
    globc['em-1cs-3-count']['value'] = dom_count
    globc['em-1cs-3-sh']['value'] = dom_sh

    i = j
    j = count
    dom_em, dom_count, dom_sh = calc_dom_params(new, i, j)
    globc['em-1cs-4']['value'] = dom_em
    globc['em-1cs-4-count']['value'] = dom_count
    globc['em-1cs-4-sh']['value'] = dom_sh

    for em in sorted(ems.keys()):
        globc[f'em-1cs-{em}-mean']['value'] = mean[ems[em]]

    prev_glob_count = globc[f'em-acs-count']['value']
    glob_mean = [globc[f'em-acs-{em}-mean']['value'] for em in sorted(ems.keys())]
    for i in range(len(glob_mean)):
        glob_mean[i] = (glob_mean[i] * prev_glob_count + mean[i] * count) / (prev_glob_count + count)

    globc[f'em-acs-count']['value'] = prev_glob_count + count
    for em in sorted(ems.keys()):
        globc[f'em-acs-{em}-mean']['value'] = glob_mean[ems[em]]


def analyze_cycle(globc, flag, cap):
    last_shot = time.time_ns()
    analyze_period = 100_000_000 # ns

    data = []

    while flag[0]:
        if time.time_ns() - last_shot < analyze_period:
            continue

        last_shot = time.time_ns()
        ret, frame = cap.read()
        if not ret:
            break

        try:
            analyses = DeepFace.analyze(frame, actions=['emotion'], enforce_detection=False)
            for result in analyses:
                emotions_list = sorted(result['emotion'].items())
                data.append([float(em[1]) / 100 for em in emotions_list])
                print(emotions_list)
                break

        except Exception as _:
            pass
    update_glob(data, globc)

if __name__ == "__main__":
    analyze_cycle()
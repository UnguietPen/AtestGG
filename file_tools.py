from pathlib import Path


def topic_counter_old(files):
    topics = {}
    for f in files:
        s = f.rfind("/")
        fs = f[s+1::]
        t = fs[1:3]
        if t not in topics:
            topics[t] = 1
        else:
            topics[t] += 1
    return topics


def level_counter_old(files):
    levels = {}
    for f in files:
        s = f.rfind("/")
        fs = f[s+1::]
        l = fs[0]
        if l not in levels:
            levels[l] = 1
        else:
            levels[l] += 1
    return levels

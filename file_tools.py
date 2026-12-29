def question_counter_old(files):
    topics = {}
    levels_total = {}
    for f in files:
        start = f.rfind("/")
        file_name = f[start+1::]
        level = file_name[0]
        topic = file_name[1:3]
        if topic not in topics:
            topics[topic] = {"total":1}
        else:
            topics[topic]["total"] += 1
        if level not in topics[topic]:
            topics[topic][level] = 1
        else:
            topics[topic][level] += 1
        if level not in levels_total:
            levels_total[level] = 1
        else:
            levels_total[level] += 1
    return topics, levels_total

def get_level_old(file):
    return file[0]

def get_topic_old(file):
    return file[1:3]
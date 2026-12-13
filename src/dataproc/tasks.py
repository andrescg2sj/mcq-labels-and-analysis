import argparse

from dataproc.quant.sources import EXPERTS_R2

USERNAMES = EXPERTS_R2



codes = [chr(i+ord("A")) for i in range(0,7)]

def read_distribution(path):
    """
    returns a dictionary with the distribution of tasks
    {user: [task1, task2, ...]}
    """
    dist = {}
    with open(path, "rt") as file_in:
        for line in file_in:
            line = line.strip()
            if len(line) > 0:
                parts = line.strip().split()
                code = parts[0]
                item = parts[1]
                tasks = dist.get(code, [])
                tasks.append(item)
                dist[code] = tasks
    return dist

def write_distribution(path, dist):
    """
    Write the distribution to a file
    """
    with open(path, "wt") as file_out:
        for user in dist:
            tasks = dist[user]
            for task in tasks:
                file_out.write(f"{user} {task}\n")

def invert_distribution(dist):
    """
    Invert distribution. Create a dictionary that assigns usernames to each exercise.xo

    Returns:
    
    """
    elems = {}
    for user in dist:
        for e in dist[user]:
            users = elems.get(e,[])
            users.append(user)
            elems[e] = users
    return elems

def check_distribution(dist: dict):
    elems = invert_distribution(dist)
            
    print("redundancy:")
    redundancies = []
    for e in elems:
        redundancy = len(elems[e]) 
        redundancies.append(redundancy)
        print(e, redundancy)
    print("min:", min(redundancies))
    print("tasks:", len(elems))

    for username in dist.keys():
        print(username, len(dist[username]))

    print("Overlap:")
    usernames = list(dist.keys())
    print(usernames)

    matrix = []
    for i in range(len(usernames)):
        matrix.append([])
        set_i = set(dist[usernames[i]]) 
        for j in range(len(usernames)):
            set_j = set(dist[usernames[j]]) 
            common = set_i.intersection(set_j)
            matrix[i].append(len(common))
        print(matrix[i])

    
def convert(path):

    decode = dict(zip(codes, USERNAMES))
    with open(path, "rt") as file_in:
        for line in file_in:
            parts = line.strip().split()
            code = parts[0]
            number = parts[1]
            username = decode[code]

            print(f"{username} andres/exgen-mixed/20250207-105114/exercise--{number}.json")
            

def list_tasks(path, username):
    dist = read_distribution(path)
    for filename in dist[username]:
        print(filename)
    
def show_distribution(dist):
    """
    Show the distribution of tasks
    """
    for user in dist:
        for task in dist[user]:
            print(f"{user} {task}")

def read_list(path, column=0):
    with open(path, "rt") as file_in:
        return [line.split()[column] for line in file_in if line.strip() != ""]

            
def list_exercises(path):
    """
    Show a sorted list of exercises in a tasks file.
    """

    files = read_list(path, column=1)

    unique_files = set(files)
    sorted = list(unique_files)
    sorted.sort()
    for filename in sorted:
        print(filename)

def list_users(path):
    """
    Show the list of unique users in a tasks file.
    """

    files = read_list(path)

    unique_users = set(files)
    sorted = list(unique_users)
    sorted.sort()
    for username in sorted:
        print(username)


    #offset = 20
    #for i, src_path in enumerate(tasks, offset):
    #    location, filename = os.path.split(src_path)
    #    out_filename = "ejercicio%02d.py" % i 
    #    dst_path = os.path.join(dst_folder, out_filename)
    #    extract_codeblock(src_path, dst_path)
    #TODO

def lookup_users(distribution_path, tasks_path):
    dist = read_distribution(distribution_path)
    tasks = read_list(tasks_path)

    #print("G:", el[8])
    #print("T:", tasks[7])
    #print(el[8] == tasks[7])
    #print(tasks[7] in el)
    

    
    for task in set(tasks):
        users = [user for user, user_tasks in dist.items() if task in user_tasks]
        print(f"{task}", " ".join(users))



if __name__ == "__main__":

    parser = argparse.ArgumentParser(prog='tasks')
    subparsers = parser.add_subparsers(help='subcommand help', dest="subcommand")
    parser_s = subparsers.add_parser('check', help='check the consistency of a task distribution')
    parser_s.add_argument("path")
    parser_c = subparsers.add_parser('files', help='files help')
    parser_c.add_argument("path")
    parser_u = subparsers.add_parser('users', help='list help')
    parser_u.add_argument("path")
    parser_t = subparsers.add_parser('tasks', help='list help')
    parser_t.add_argument("path")
    parser_t.add_argument("username")
    parser_e = subparsers.add_parser('extract', help='list help')
    parser_e.add_argument("path")
    parser_lu = subparsers.add_parser('lookup', help='Show users assigned to these tasks')
    parser_lu.add_argument("distribution", help="file that contains distribution")
    parser_lu.add_argument("tasklist",help="file that contains task list")

    args = parser.parse_args()

    if args.subcommand == "check":

        dist = read_distribution(args.path)
        check_distribution(dist)
    elif args.subcommand == "files":
        #list_exercises("round1-tasks.txt")
        list_exercises(args.path)

    elif args.subcommand == "users":
        #list_users("round1-tasks.txt")
        list_users(args.path)
    elif args.subcommand == "tasks":
        list_tasks(args.path,args.username)

    elif args.subcommand == "lookup":
        lookup_users(args.distribution,args.tasklist)

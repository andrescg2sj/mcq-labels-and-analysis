"""
Docstring for dataproc.round3.extended

Tasks:

- [ ] Define and document names: aggregated, solved, etc

"""


import argparse
import os
from dataproc.round3.analysis.combinations import count_issue_combinations
from dataproc.round3.analysis.issues import fine_item_correlation, study_linear_regression, defects_distribution
from dataproc.round3.charts import all_defects_histograms, histogram_by_defects, plot_linear_regression, show_defect_pie, show_defects_correlation
from dataproc.round3.basic import DATA_FILE_R3, _old_merge, solve_coflicts, user_stats
from dataproc.round3.charts import show_fine_item_correlation, show_issue_count, show_one_issue_classification
from dataproc.round3.config import AGGREGATED_INT_PATH, COORD_USER, DEFAULT_RESOLVE, DIRECT_MERGE_FIELDS, NC_R3_USERS, OUT_PATH, R3_EXTENDED_FIELDS, R3_FIELD_IDS, ROUND3_USERS, SOLVED_PATH_R3
from dataproc.round3.layout import DetailLog
from dataproc.round3.merge import add_min_max, combine_solve_data, count_defects, split_aggrement_disaggr, save_updated, exercise_ref_tail, update_solve
from dataproc.round3.merge2 import update_solve_v2
from dataproc.round3.utils import diff_fields_as_dict
from dataproc.statmetrics import count_disparities, show_disparities
from dataproc.tools import RP_HEADING, TABLE_PATH_PATTERN


import plotly.io as pio


import pandas as pd
import numpy as np

from sklearn.metrics import mean_absolute_error

from dataproc.utils import END_LINE, load_list, save_list, separator, show_list
from report.tables import Table

# Avoid conflicts with VSCode and browser.
#pio.renderers.default = "browser"
pio.renderers.default = "firefox"


NAN64 = np.float64(np.nan)

#VERBOSE = 0

DETAIL = DetailLog()

CONFLICT_EXERCISES_LIST = "out/check/conflicts.txt"

#Headers: exercise,enough-info,correct-answer,distinct-options,obviously-wrong,code-correctness,appropriateness,clarity,difficulty,quality,users
DIS_MERGED_DATA_FILE_R3 = "data/labels/merged/merge-discard-20260513.csv"
RES_MERGED_DATA_FILE_R3 = "data/labels/merged/merge-resolve-20260506.csv"
#merge-resolve-

def load_r3_redundant_reviews():

    conflict_exercises = load_list(CONFLICT_EXERCISES_LIST)
    print("loading dataframe")

    df = pd.read_csv(SOLVED_PATH_R3)
    df = df[df["users"] == 2]
    df = df[~df["exercise"].isin(conflict_exercises)]
    print("Entries:", len(df))
    print("Exercises:", len(df["exercise"].unique()))
    return df


def load_data_file(mode = "discard"):
    if mode == "discard":
        return pd.read_csv(DIS_MERGED_DATA_FILE_R3)
    return  pd.read_csv(RES_MERGED_DATA_FILE_R3)

def load_r3_merged_reviews_red(mode = "discard"):
    df = load_data_file(mode)
    df = df[df["users"] == 2]
    return df

    
    

def check_files():
    users = NC_R3_USERS.copy()
    for user in users:
        path = TABLE_PATH_PATTERN.format(username=user)
        with open(path, "rt") as file_in:
            line = next(file_in)
            parts = line.split(",")
            if not "exercise" in parts:
                print("Warning! Wrong column format:", user)
                return
    print("All headings are correct")
    


def build_aggregated_decision_dataframe():
    """
    Agregate all data from agreement interviews.
    """
    users = NC_R3_USERS.copy()
    dataframes = []
    for user in users:

        path = TABLE_PATH_PATTERN.format(username=user)
        df = pd.read_csv(path)

        #add username column
        df["username"] = [user] * len(df)
        df['exercise'] = df['exercise'].apply(lambda x: RP_HEADING + str(x))

        dataframes.append(df)

    aggregated = pd.concat(dataframes, ignore_index=True)
    return aggregated


def write_final_stats(item_count, quality_df, grp_df):
    for i in item_count:
        if len(item_count[i]) > 0:
            #sorted = sort_by_quality(item_count[i], df)
            
            selected_df =quality_df.loc[quality_df.index.isin(item_count[i])]
            sorted_quality_df = selected_df.sort_values("quality")
            #quality_df = df[df["exercise"] in item_count[i]]

            
            output_filename = os.path.join(OUT_PATH, f"{i}-defects.txt")
            #print("Writing:", output_filename)
            #with open(output_filename, "w") as file_out:
            for exercise,q in sorted_quality_df.iterrows():
                if grp_df.loc[exercise,"users"] < 2:
                    print("skipping (olny 1 review)", exercise)
                else:
                    print(exercise, q)
                    #print(exercise, q, file=file_out)




def final_stats(grp_df: pd.DataFrame, quality_df: pd.DataFrame, write=False):
    """
    Docstring for final_stats
    
    Arguments:
    - grp_df: Description
    - quality_df: contains two columns: "exercise" and "quality".
    """

    item_count = count_defects(grp_df)
    for i in item_count:
        print(f"{i} defects: {len(item_count[i])} exercises")

    for exercise in item_count[0]:
        #row = grp_df.loc[exercise,:].values.tolist()
        print(f"{exercise_ref_tail(exercise)} users:{grp_df.loc[exercise,"users"]}")
        

    #print("0 defects")
    #sort_by_quality(item_count[0], df)
    if write:
        write_final_stats(item_count, quality_df, grp_df)

    #quality

        #min_q = min(quality)

    

def test_resolve(write=False):

    # "baseline" resolve
    df = pd.read_csv(DATA_FILE_R3)
    solve_df = pd.read_csv(DEFAULT_RESOLVE)

    #merge
    grp_df =  _old_merge(df, solve_df)
    show_disparities(grp_df, R3_FIELD_IDS, True, True)

    

    print("==final stats==")
    quality_df = df[["exercise","quality"]]
    final_stats(grp_df, quality_df, write)
    user_stats(df)
    #load registers
    #full = load_full_dataframe()
    #solve_df2 = extract_consensus(full)
    add_min_max(df, grp_df)

    grp_df.to_csv(os.path.join(OUT_PATH,"solved.csv"))




def describe_solved():
    grp_df = pd.read_csv(SOLVED_PATH_R3)
    print(grp_df.describe())

def show_linear_regression(grp_df, parameter):
    """
    Docstring for show_regression
    
    Arguments:
    - parameter: 'difficulty' or 'quality'
    """

    print(f"== {parameter} ==")
    model = study_linear_regression(grp_df, parameter, "defects")
    plot_linear_regression(grp_df, model, parameter, "defects")


def write_defects_dist_table(defects_data : dict, output_path = None, fields = R3_EXTENDED_FIELDS):
    """_summary_

    Args:
        defects_data (dict): _description_
        output_path (_type_, optional): _description_. Defaults to None.
    """
    if output_path is None:
        output_location = os.path.expanduser("~/Documentos/Doctorado/01 Seguimiento/2026-03-24")
        output_path = os.path.join(output_location,"defects-r3.html")

    t = Table(names=["item","defects", "percent"])
    fields.reverse()
    for item in fields:
        perc = defects_data[item] *100 / 160
        text_perc = f"{perc:.1f}%"
        t.add_row([item, defects_data[item], text_perc])
    
    with open(output_path,"wt") as file_out:
        file_out.write(t.to_html())

def show_final_stats(verbose=1):
    """

    """
    df = pd.read_csv(SOLVED_PATH_R3)

    #Check data
    assert "exercise" in df.columns.values, "No exercise column"
    assert len(df) <= 180, f"Number of rows: {len(df)}"
    
    #final_stats(df, df[["exercise", "quality"]], True)

    # "perfect" exercises
    perf_df = df[df["defects"] == 0]
    print("perfect count:",len(perf_df))
    if verbose > 1:
        for ex in perf_df["exercise"].values:
            print(" ", ex)
    
    #

    column_counts = df.groupby("users")["users"].value_counts() 
    print(column_counts)


def filter_out_empty(df):
    vector = ~df[R3_FIELD_IDS].isna()
    for item in R3_FIELD_IDS[1:]:
        vector = (vector | (~df[item].isna()))

    selected_df = df[vector]
    return selected_df

def field_data_is_empty(row):
    for field in R3_FIELD_IDS:
        if not np.isnan(row[field]):
            return False
    return True

def get_nonempty_exercises(df : pd.DataFrame):
    """This function filters out rows with no data in fields.

    Args:
        df (pd.DataFrame): e.g. AGGREGATED_INT_PATH (aggregated interviews)

    Returns:
        _type_: _description_
    """
    exercises = []
    for item in df.index:
        row = df.loc[item]
        if not field_data_is_empty(row):
            exercises.append(row["exercise"])
    return set(exercises)
        


def update_info(perform_test : bool):
    res_df = pd.read_csv(DEFAULT_RESOLVE)
    print("Default exercises:", len(res_df["exercise"].unique()))
    relev_df = res_df[~res_df["field_id"].isin(["difficulty","quality"])]
    print("Relevant:", len(relev_df["exercise"].unique()))

    full = pd.read_csv(AGGREGATED_INT_PATH)
    print("Solved exercises:", len(full["exercise"].unique()))
    print("0,ef:", full.at[0,"enough-info"], np.isnan(full.at[0,"enough-info"]))
        
    non_empty_exc = get_nonempty_exercises(full)
    #print("Non empty exercises:", len(non_empty["exercise"].unique()))
    print("Non empty exercises:", len(non_empty_exc))

    solve_df2, dis_df = split_aggrement_disaggr(full)
    print("Interviews data:")
    print("- Aggreement exercises:", len(solve_df2["exercise"].unique()))
    print("- Disaggrement exercises:", len(dis_df["exercise"].unique()))

    defres = set(res_df["exercise"].unique())
    cons = set(solve_df2["exercise"].unique())

    print("present in default:", len(cons.intersection(defres)))
    print("present in relevant:", len(cons.intersection(relev_df["exercise"].unique())))

    if perform_test:
        update_solve()



def fix_interviews(int_df : pd.DataFrame, selected_exercises : list[str], resolve_df : pd.DataFrame = None):
    """Add default resolves for COORD_USER

    Args:
        int_df (pd.DataFrame): _description_
        selected_exercises (list[str]): exercises assigned to COORD_USER

    Returns:
        _type_: _description_
    """
    if resolve_df is None:
        resolve_df = pd.read_csv(DEFAULT_RESOLVE)
    
    print("exercises from {COORD_USER}:", len(selected_exercises))
    
    #TODO: hay que buscarlos indirectamente por ejercicio...
    and_df = resolve_df[resolve_df["exercise"].isin(selected_exercises)]
    print("resolve - selected:", len(and_df))
    updated_df = combine_solve_data(int_df, and_df)        


    return updated_df


def direct_merge(steps =0, write=False, mode = "nothing"):
    resolve_missing = (mode == "resolve")
    #Brute data from platform (stacked)
    df = pd.read_csv(DATA_FILE_R3)
    print("Brute data: ")
    print("- Entries: ", len(df))
    print("- Exercises: ", len(df["exercise"].unique()))


    if steps >= 1:
        int0_df = pd.read_csv(AGGREGATED_INT_PATH)
        and_exc = df[df["username"] == COORD_USER]["exercise"].unique()

        int_df = fix_interviews(int0_df, and_exc)
        solve_exercises = int_df["exercise"].unique()
        print("Solved exercises:", len(solve_exercises))
            
        non_empty_exc = get_nonempty_exercises(int_df)
        #print("Non empty exercises:", len(non_empty["exercise"].unique()))
        print("Non empty exercises:", len(non_empty_exc))

        solve_df2, dis_df = split_aggrement_disaggr(int_df)
        print("Interviews data:")
        print("- Aggreement exercises:", len(solve_df2["exercise"].unique()))
        dis_list = dis_df["exercise"].unique()
        print("- Disaggrement exercises:", len(dis_list))
        show_list(dis_list, indent=2)
        
        #assert len(solve_df2["exercise"].unique()) + len(dis_df["exercise"].unique()) == len(non_empty_exc)
        
        #for ex in dis_df["exercise"].unique():
        #    print("   ",ex)

    #hay que transformar


    if steps >= 2:
        #update with COORD_USER reviews
        #------------------
        print("Merging:")
        solved_df = solve_coflicts(df, solve_df2)
        print("Solved - lines:", len(solved_df))

        print(separator())
        print("Post-merge:")
        #show_disparities(solved_df, R3_EXTENDED_FIELDS, False, False)

        # Los que permanencen sin resolver
        diff_fields_rows = count_disparities(solved_df, fields=R3_EXTENDED_FIELDS)
        diff_fields = diff_fields_as_dict(diff_fields_rows)


        diff_excs = set(diff_fields.keys())
        print("Exercises with differences:", len(diff_excs))
        print("   Disparities:", len(diff_fields_rows))
        
        if write:
            csv_filename = DIRECT_MERGE_FIELDS
            #save_list(diff_excs, list_filename)
            with open(csv_filename, "wt") as file_out:
                for row in diff_fields_rows:
                    file_out.write(",".join(row)+ END_LINE)
            print(f"saved to {csv_filename}")
        
        #one review
        one_rev_exc = set(solved_df[solved_df["users"] == 1].index)
        print("One reviewer excs:", len(one_rev_exc))

        #
        print("  Common (one reviewer and not resolved):", len(diff_excs.intersection(one_rev_exc)))
        diff_minus_ore = diff_excs.difference(one_rev_exc)
        print("  Remaining (not resolved, two reviewers):", len(diff_minus_ore))
        
        conflict_exercises = load_list(CONFLICT_EXERCISES_LIST)
        dmo_minus_conf = diff_minus_ore.difference(conflict_exercises)
        print("    Without conflicts:", len(dmo_minus_conf))
        show_list(dmo_minus_conf, indent=6)
        if write:
            save_list(dmo_minus_conf, "out/datatrac/dmerge-plus-ar-mc.txt")

        print("Differences present in solve:", len(set(solve_exercises).intersection(one_rev_exc)))
        print("Differences present in solve (non-empty):", len(set(non_empty_exc).intersection(one_rev_exc)))
        
        def_solv_df = pd.read_csv(DEFAULT_RESOLVE)
        ds_exc = def_solv_df["exercise"].unique()
        print("Differences present in default-resolve:", len(set(ds_exc).intersection(diff_excs)))
        for exercise in diff_excs:
            exercise_df = def_solv_df[def_solv_df["exercise"] == exercise]
            proposed_fields = set(exercise_df["field_id"].unique())
            not_found = set(diff_fields[exercise]).difference(proposed_fields)
            #print(f" {exercise_ref_tail(exercise)} -> not found:", len(not_found))
            if resolve_missing:
                for field in diff_fields[exercise]:
                    field_df = exercise_df[exercise_df["field_id"] == field]
                    if len(field_df) == 1:
                        solved_df.at[exercise,field] = exercise_df.at[field_df.index[0], "result"]
                    else:
                        print("Unexpected number of entries:", len(field_df))


    
    if mode == "discard":
        #discord
        solved_df = solved_df[~solved_df.index.isin(diff_excs)]
        print("Not solved removed.")

    #final check. At this point, there should be no unresoved
    last_diff_rows = count_disparities(solved_df,fields=R3_EXTENDED_FIELDS)
    # at this point
    if len(last_diff_rows) > 0:
        print(f"Warning! {len(last_diff_rows)} not resolved.")

        
    print("Final dataframe size:", len(solved_df))
    return solved_df
   



if __name__ == "__main__":
    #register_format_test()
    #clean_data()
    #test_resolve(False)
    #test_df()
    
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="subcommand")
    parser_su = subparsers.add_parser("saveupdate", help="Save review data including updates from intreviews.")
    parser_su.add_argument("-o","--output", default=SOLVED_PATH_R3)
    parser_ck = subparsers.add_parser("check")
    parser_st = subparsers.add_parser("stats")
    parser_st.add_argument("target", choices=["solved"])
 
    parser_ag = subparsers.add_parser("describe")
    parser_ag.add_argument("target", choices=["solved"])
    parser_reg = subparsers.add_parser("regression")
    parser_reg.add_argument("parameter", choices=["quality","difficulty"], default="quality")
    parser_gn = subparsers.add_parser("generate")
    parser_gn.add_argument("target", choices=["aggregated"])
    parser_gn.add_argument("output", help="Filename to output aggregated dataframe to.")
    parser_hg = subparsers.add_parser("histogram")
    parser_hg.add_argument("parameter", choices=["quality","difficulty"], default="quality")
    parser_hg.add_argument("defects", nargs="?", type=int)
    parser_df = subparsers.add_parser("issues")
    parser_df.add_argument("aspect", nargs="?")
    parser_df.add_argument("-s","--show",action="store_true")
    parser_ui = subparsers.add_parser("updateinfo", help="Calculate updates, without saving")
    parser_ui.add_argument("-t", "--test", action="store_true")
    parser_ui.add_argument("-e", "--experiment", action="store_true")
    parser_mg = subparsers.add_parser("merge", help="Merge brute data with interviews")
    parser_mg.add_argument("-s", "--step", nargs="?", type=int,default=0)
    parser_mg.add_argument("-m", "--mode", choices=["nothing","discard","resolve"], nargs="?", default="nothin")
    parser_mg.add_argument("-o", "--output", help="Output filename")
    
    args = parser.parse_args()

    if args.subcommand == "saveupdate":
        save_updated(args.output)
    elif args.subcommand == "merge":
        solved_df = direct_merge(args.step, mode=args.mode)
        if args.output is not None:
            if args.output.lower()[-4:] == ".csv":
                solved_df.to_csv(args.output)
            else:
                print("Cannot save data with that extension:", args.output)
            
    elif args.subcommand == "updateinfo":
        if args.experiment:
            update_solve_v2()
        else:
            update_info(args.test)
    elif args.subcommand == "stats":
        if args.target == "solved":
            show_final_stats()
    elif args.subcommand == "describe":
        if args.target == "solved":
            describe_solved()
    elif args.subcommand == "generate":
        if args.target == "aggregated":
            agg = build_aggregated_decision_dataframe()
            agg.to_csv(args.output)
    elif args.subcommand == "check":
        check_files()
    else:

        df = load_r3_redundant_reviews()

        if args.subcommand == "histogram":
            if args.defects is None:
                all_defects_histograms(df, args.parameter)
            else:
                histogram_by_defects(df, args.defects)

        elif args.subcommand == "regression":
            show_linear_regression(df,args.parameter)


        elif args.subcommand == "issues":
            if args.aspect == "corr":
                show_defects_correlation(df)
            elif args.aspect == "finecorr":
                dist_corr = fine_item_correlation(df)
                if args.show:
                    show_fine_item_correlation(dist_corr)

            elif args.aspect == "dist":
                defects_distribution(df)
                #write: write_defects_distribution()
                #show: show_defects_distribution()
            elif args.aspect == "count":
                show_issue_count(df)
            elif args.aspect == "class-one":
                show_one_issue_classification(df)
            elif args.aspect == "class":
                for N in range(2,6):
                    count_issue_combinations(df, N)
                    print("----")
            else:
                show_defect_pie(df, args.aspect)
                #for item in R3_CORE_FIELDS:
                #    print("item:", item)
                    
            pass



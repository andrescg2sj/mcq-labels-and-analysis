import argparse
import pandas as pd
from dataproc.round3.extended import load_r3_merged_reviews_red, load_r3_redundant_reviews
from dataproc.reports.common import _OLD_calculate_global_correction


def show_stats(df  : pd.DataFrame):
    _OLD_calculate_global_correction(df, code_mask = True)

    print("All exercises:", len(df))
    
    rdt_df = df[df["users"] > 1] 
    print("Redundant exercises:", len(rdt_df))
    correct_df = df[df["correct"]]
    num_cr = len(correct_df)
    
    print(f"Correct exercises: {num_cr}")

    useful_df = correct_df[correct_df["quality"] >= 2]    
    print("Useful exercises (quality >= 2)",len(useful_df))
    quality_df = correct_df[correct_df["quality"] >= 3]
    print("Quality exercises (quality >= 3)",len(quality_df))

    

    pass


if __name__ == "__main__":

        #test_df()
    
    parser = argparse.ArgumentParser()
    parser.add_argument("-i", "--images", choices=["file","browser", "none"],nargs="?", default="none")
    parser.add_argument("-d", "--datasource", choices=["redundant","discard", "resolve"],nargs="?", default="discard")
    """
     subparsers = parser.add_subparsers(dest="subcommand")
    parser_cr = subparsers.add_parser("check", help="Data and procedure checks")
    parser_cr = subparsers.add_parser("correlations", help="calculate correlations")
    parser_cr.add_argument("indep", choices=["Q6", "Q7"])
    parser_cr.add_argument("-p", "--plot", action="store_true")
    parser_cr.add_argument("-d", "--detail", nargs="?", type=int, default=0)
    parser_cr.add_argument("-s", "--set", nargs="?", help="Specify a subset of exercises")
    parser_rq = subparsers.add_parser("RQ", help="answer RQs")
    parser_rq.add_argument("item", default="5b")
    parser_rq.add_argument("plottype", nargs="?", default="")
    parser_rq.add_argument("-v", "--verbose", type=int, default=0)
    parser_rq.add_argument("-q","--quality", type=float, nargs="?", default=3.0)
    parser_rq.add_argument("-n","--numquestions", type=int, nargs="?", default=5)
    parser_rq.add_argument("-s", "--set", nargs="?", help="Specify a subset of exercises")
    """

    args = parser.parse_args()


    
    if args.datasource == "redundant":
        df = load_r3_redundant_reviews()
    elif args.datasource == "discard":
        print("Loading merged reviews with DISCARDED conflicts.")
        df = load_r3_merged_reviews_red(mode = "discard")
    elif args.datasource == "resolve":
        df = load_r3_merged_reviews_red(mode = "resolve")


    show_stats(df)
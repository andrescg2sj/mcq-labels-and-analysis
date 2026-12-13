

import argparse

from dataproc.charts import double_histogram
from dataproc.quant.sources import DIFFICULTY_DATA_R2
from dataproc.statistics import difficulty_stats
import plotly.io as pio


pio.renderers.default = "firefox"


if __name__ == "__main__":
    #register_format_test()
    #clean_data()
    #test_resolve(False)
    #test_df()
    
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="subcommand")
    parser_hg = subparsers.add_parser("histogram")
    parser_hg.add_argument("parameter", choices=["quality","difficulty"], default="quality")
    parser_sd = subparsers.add_parser("showdata")
    parser_sd.add_argument("parameter", choices=["quality","difficulty"], default="quality")

    args = parser.parse_args()

    if args.subcommand == "histogram":
        if args.parameter == "difficulty":
            filename = DIFFICULTY_DATA_R2
            revs2, revs3 = difficulty_stats(filename) 
            double_histogram(revs2,revs3)

    elif args.subcommand == "showdata":
        if args.parameter == "difficulty":
            filename = DIFFICULTY_DATA_R2
            revs2, revs3 = difficulty_stats(filename) 
            double_histogram(revs2,revs3)
        else:
            print("Not implemented")
        pass

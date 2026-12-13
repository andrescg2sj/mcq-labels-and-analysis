"""
Data Capture Optimization

Reference:
https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.binomtest.html
    
"""

import argparse
from scipy.stats import binomtest
from math import sqrt

def test1():
    # Observed successes (conversions with new button)
    x_new = 75
    # Total trials (visitors)
    n_new = 500
    # Hypothesized probability (old conversion rate)
    p_old = 0.12

    # Perform a one-sided binomial test (alternative='greater')
    result = binomtest(x_new, n_new, p=p_old, alternative='greater')

    p_value_ab = result.pvalue
    print(f"New button conversions: {x_new} out of {n_new} visitors")
    print(f"Old conversion rate (hypothesized): {p_old}")
    print(f"P-value (one-sided 'greater'): {p_value_ab:.4f}")

    alpha = 0.05
    if p_value_ab < alpha:
        print(f"Since p-value ({p_value_ab:.4f}) < alpha ({alpha}), we reject the null hypothesis. The new button significantly improved the conversion rate.")
    else:
        print(f"Since p-value ({p_value_ab:.4f}) >= alpha ({alpha}), we fail to reject the null hypothesis. There isn't enough evidence to say the new button improved conversions.")

def dataset_example():

    #N = 500 # dataset size
    H = 500 # human reviews

    measured_success_rate = 0.6
    success_n = int(measured_success_rate * H)

    result = binomtest(success_n, H, alternative="two-sided")
    p_value = result.pvalue
    print("success cases:", success_n)
    print("trial cases:", H)
    print(f"P-value (two-sided): {p_value:.4f}")
    
def find_minimum_sample_size(rate, alpha):
    """Find minimum sample size that provides a p-value greater than alpha when rate (proportion success/total) is observed.

    Args:
        rate (float): proportion of successes vs total experiments.
        alpha (float): minimum acceptable p-value.
    """
    lower = 1
    higher = 1000

    p_low = 1
    p_high = 0

    while (higher - lower) > 1:
        mid =int((lower + higher) / 2)
        
        success_n = int(rate*mid)
        result = binomtest(success_n, mid, alternative="two-sided")
        p_value = result.pvalue
        if p_value > alpha:
            lower = mid
        else:
            higher = mid
    print("lower:", lower)
    print("higher:", higher)
    print("p_value:", p_value)
 
def simple_test():
    pass

def sweep(success, total):
    print("sucess:", success)
    print("total:", total)
    rate = args.success/float(args.total)
    N = 10
    for x in range(N+1):
        rate = x/N
        result = binomtest(success, total, rate, alternative="less")
        print(f"{x}. rate={rate:.2f} P-value: {result.pvalue:.4f}")


def Wilson(rate : float, trials : int):
    """_summary_

    See:
    https://statisticsfundamentals.com/confidence-intervals/wilson-score-interval/

    Args:
        rate (_type_): _description_
    """
    # p̃ = [p̂ + z²/2n ± z√(p̂(1−p̂)/n + z²/4n²)] / (1 + z²/n)
    # critical value (1.96 for 95% confidence)
    z = 1.96

    offset = rate + z**2/(2*trials)
    disc = z*sqrt(rate*(1-rate)/trials + z**2 / (4*trials**2))
    denom = (1 + z**2/trials)

    low = (offset - disc)/denom
    high = (offset + disc)/denom
    print(f"{low:.5f}-{high:.5f}")






if __name__ == "__main__":

    parser = argparse.ArgumentParser()
    
    subparsers = parser.add_subparsers(dest="subcommand")
    parser_tt = subparsers.add_parser("test", help="Test functions")
    parser_ex = subparsers.add_parser("example", help="Example of...")
    parser_fn = subparsers.add_parser("find", help="Example of...")
    parser_fn.add_argument("rate", type=float, help="Proportion of success and total experiments.")
    parser_fn.add_argument("alpha", type=float, help="Minimum p-value")
    parser_sm = subparsers.add_parser("simple", help="Example of...")
    parser_sm.add_argument("success", type=int, help="Number of successes.")
    parser_sm.add_argument("total", type=int, help="Total trials.")
    parser_sw = subparsers.add_parser("sweep", help="Example of...")
    parser_sw.add_argument("success", type=int, help="Number of successes.")
    parser_sw.add_argument("total", type=int, help="Total trials.")
    parser_sw = subparsers.add_parser("wilson", help="Example of...")
    parser_sw.add_argument("success", type=int, help="Number of successes.")
    parser_sw.add_argument("total", type=int, help="Total trials.")
        
    args = parser.parse_args()

    if args.subcommand == "test":
        test1()
    elif args.subcommand == "example":
        dataset_example()
    elif args.subcommand == "find":
        find_minimum_sample_size(args.rate, args.alpha)
    elif args.subcommand == "simple":
        rate = args.success/float(args.total)
        print("rate:", rate)
        result = binomtest(args.success, args.total, rate, alternative="two-sided")
        print("P-value:", result.pvalue)
        print("CI:", result.proportion_ci())

    elif args.subcommand == "sweep":
        sweep(args.success, args.total)
    elif args.subcommand == "wilson":
        rate = args.success/args.total
        print(f"rate: {rate:.4f}")
    
        Wilson(rate, args.total)


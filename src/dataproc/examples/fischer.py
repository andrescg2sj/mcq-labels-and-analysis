import numpy as np
from scipy.stats import chi2_contingency

# Example 2x3 contingency table:
# Rows: Alice, Bob
# Columns: Ratings 1, 2, 3
data = np.array([
    [10, 25, 15],  # Alice
    [20, 15, 15]   # Bob
])

def fisher_calc():
    # --- Fisher's exact test for r×c ---
    # You need to install fisher library: pip install fisher
    try:
        from fisher import pvalue_nway
        p_fisher = pvalue_nway(data)
        print("\nFisher's exact test (generalized) results:")
        print(f"Left p = {p_fisher.left_tail}, Right p = {p_fisher.right_tail}, Two-tailed p = {p_fisher.two_tail}")
    except ImportError:
        print("\nFisher's exact test for r×c requires the 'fisher' package. Install it with:")
        print("pip install fisher")


if __name__ == "__main__":
    #fisher_calc()

    print("Contingency Table:")
    print(data)

    # --- Chi-square test ---
    chi2, p_chi2, dof, expected = chi2_contingency(data)
    print("\nChi-square test results:")
    print(f"Chi2 statistic = {chi2:.4f}, p-value = {p_chi2:.4f}, dof = {dof}")
    print("Expected frequencies:")
    print(expected)



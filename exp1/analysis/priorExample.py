
# Example problem 5


def Entropy(options):
    E = 0
    for p in options:
        E -= p * np.log2(p)
    return E 


graphPriors = np.array([.01,.99])
currentEnt = Entropy(graphPriors)

N1OutcomeLiks = np.matrix([[0, 1], [.8, .2]])
N2OutcomeLiks = np.matrix([[.96,.04],[0, 1]])

N1_Lik = graphPriors* N1OutcomeLiks
N2_Lik = graphPriors* N2OutcomeLiks

N1_IG = 

(N1OutcomeLiks * graphPriors)/ N1_Lik

N1OutcomeLiks
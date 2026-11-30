
import sys
sys.path.append("/Users/annacoenen/Dropbox/NYU/ActiveCausalLearning - GIT/AllExpCode")

import pdb
import numpy as np
from scipy import stats
import matplotlib.pyplot as plt
import pickle
import pandas as pd






def plot_predictions( comparisons, nodeNames, discreteVals,priorG,causalStrength):
    numComparisons = len(comparisons)
    fig = plt.figure()
    states = getStates(nodeNames,discreteVals)

    for graphs in comparisons:
        likelihoods = get_likelihoods(paradigm, graphs, nodeNames,discreteVals,states,causalStrength)
        infogainStats = optimal_intervention(states,graphs,0,nodeNames,discreteVals,likelihoods,priorG)
        # Get interventions with SOME expected information gain
        indGain = np.array(infogainStats[3]) > -1
        indGain = np.array(infogainStats[3])[:,1] == discreteVals[0]
        interventions = np.array(infogainStats[3])[indGain]
        expGains = 1 - (-np.array(infogainStats[2])[indGain])

        # Get number of predicted changes for those interventions
        expchangeStats = mostchange_intervention(states,graphs,0,nodeNames,discreteVals,likelihoods,priorG)
        expChanges = np.array(expchangeStats[2])[indGain]

        #  Get link statistics
        [expChildren,expParents,expNeighbors,numDifferentLinks] = count_links(paradigm, graphs, discreteVals,nodeNames,causalStrength,states, priorG)


        # Plot
        N = range(len(interventions))
        conds = 4

        expGains = expGains/sum(expGains)
        expChanges = expChanges/sum(expChanges)
        expParents = expParents/sum(expParents)
        expChildren = expChildren/sum(expChildren)

        indsubplot = str(1)+str(numComparisons)+str((comparisons.index(graphs)+1))
        ax = fig.add_subplot( int(indsubplot) )
        width = .9/conds
        rects1 = ax.bar(N,expGains, width = width,color='b')
        rects2 = ax.bar(np.array(N)+width,expChanges,width = width,color='g')
        rects3 = ax.bar(np.array(N)+width*2,expParents,width = width,color='r')
        rects4 = ax.bar(np.array(N)+width*3,expChildren,width = width,color='c')

        ax.set_xticks( np.array(N) + (width*conds/2) )
        ax.set_xticklabels( interventions[:,0] )
        ax.set_ylabel( 'Expected information gain' )
        ax.set_xlabel( 'Intervention node' )
        ax.set_title( graphs[0] + ' vs ' + graphs[1])

        ax.legend( (rects1[0], rects2[0],rects3[0],rects4[0]), ('Relative exp. Infogain', 'Relative exp. Changes','Relative avg. Causes', 'Relative avg. Effects'),loc = 1 )
    plt.show()


paradigm = 'onoff'
discreteVals = ['#993333','#339999']
nodeNames1 = ['N1','N2','N3','N4']
nodeNames2 = ['N1','N2','N3']

states1 = getStates(nodeNames1,discreteVals)
states2 = getStates(nodeNames2,discreteVals)


#  Experiment 2
priorG = [.5,.5]
causalStrength = .8
comparisons =[['Diamond', 'DiamondBottomChain'],['LinktoCC', 'LinktoCCRev'],['LinktoChain', 'LinktoChain2'],['CC3', 'Chain4'],['Chain4', 'RevChain4'],['CC3', 'CCChainMix'],['Chain4', 'ChainEndNode'],['ChainEndNode', 'LinktoCE'],['LinktoCC','LinktoChain'], ['CC','CE'],['Chain','ChainRev'],['CE','Chain'],['CC','Chain']]
comparisons.sort()
graphs1 =  ['LinktoCC','LinktoChain','Diamond','DiamondBottomChain','LinktoChain2','CC3','Chain4','RevChain4','CCChainMix','LinktoCCRev','ChainEndNode','LinktoCE','DiamondReverse']
graphs2 =  ['CE','CC','Chain','ChainRev']
likelihoods = get_likelihoods(paradigm, graphs2, nodeNames2,discreteVals,states2,causalStrength)
likelihoods.update(get_likelihoods(paradigm,graphs1, nodeNames1,discreteVals,states1,causalStrength))


# Experiment 3
comparisons = [['CC','CE'],['CC','CC1'], ['CC1','CE'], ['CE','CE1'],['CE','Chain'],['CE','ChaintoEnd'],['CE','ChainMidR'], ['CC','Chain'],['CC','ChaintoEnd'],['CC','ChainMidR'], ['Chain','ChaintoEnd'],['Chain','ChainMidR'],['Chain','ChainMidL'], ['Chain','ChainRev'],['Chain','ChainRevEnd'],['CC','OneLink21'], ['CC','OneLink13'], ['CC','OneLink12'], ['CE','OneLink21'], ['CE','OneLink13'], ['CE','OneLink12'], ['Chain','OneLink12'], ['Chain', 'OneLink13'], ['Chain', 'OneLink23'], ['Chain', 'OneLink21'], ['Chain','OneLink31'], ['Chain','OneLink32']]

G1 = [['CC','OneLink21'], ['CE','OneLink12'], ['Chain', 'OneLink21'], ['Chain','OneLink32'],['CC','CC1'], ['CC','Chain'],['Chain','ChainMidL'],['CE','Chain'],['Chain','ChaintoEnd']]
G2 = [['CC','OneLink13'],['CE','OneLink21'], ['Chain', 'OneLink13'],['Chain','OneLink31'] , ['CC1','CE'],['CC','ChainMidR'], ['CE','ChaintoEnd'],['CE','ChainMidR'],['Chain','ChainRev']]
G3 = [['CC','OneLink12'], ['CE','OneLink13'], ['Chain', 'OneLink23'], ['Chain','OneLink12'], ['CC','CE'],['CC','ChaintoEnd'],['CE','CE1'],['Chain','ChainMidR'],['Chain','ChainRevEnd']]

comparisons.sort()
graphs = np.unique(np.array(comparisons)).tolist()
graphs.sort()
nodeNames = ['N1','N2','N3']
states1 = getStates(nodeNames,discreteVals)

likelihoods = get_likelihoods(paradigm,graphs, nodeNames,discreteVals,states1,causalStrength)

test = np.argsort(trials.groupby(['comparisontype'])['IGllh'].sum()).tolist()
test.reverse()
comparisonsSorted = np.array(comparisons)[test].tolist()


def plot_predictionsBycomparisonBWVert( paradigm, comparisons, discreteVals,priorG,likelihoods):
    nodeNames1 = ['N1','N2','N3','N4']
    nodeNames2 = ['N1','N2','N3']
    states1 = getStates(nodeNames1, discreteVals)
    states2 = getStates(nodeNames2, discreteVals)
    numComparisons = len(comparisons)
    fig = plt.figure()
    for graphs in comparisons:
        if graphs[0]  in ['CC', 'CC1', 'CE', 'CE1','Chain','ChainMidL','ChainMidR','ChainRev','ChainRevEnd','ChaintoEnd', 'OneLink12','OneLink13','OneLink21','OneLink23','OneLink31', 'OneLink32']:
            nodeNames = nodeNames2
            states = states2
            threenodes = 1
        else:
            nodeNames = nodeNames1
            states = states1
            threenodes = 0
        [optimalIntervention,infogainfromOptimal, expInformations, interventions] = optimal_intervention(states,graphs,0,nodeNames,discreteVals,likelihoods,priorG)
        indGain = np.array(interventions)[:,1] == discreteVals[1]
        interventions = np.array(interventions)[indGain]
        expGains = np.array(expInformations)[indGain]

        # Get number of predicted changes for those interventions
        expchangeStats = mostchange_intervention(states,graphs,0,nodeNames,discreteVals,likelihoods,priorG)
        expChanges = np.array(expchangeStats[2])[indGain]
        expChangesNAIVE = np.array(expchangeStats[1])[indGain]

        #  Get link statistics
        [expChildren,expParents,expNeighbors,numDifferentLinks] = count_links(paradigm, graphs, discreteVals,nodeNames,causalStrength,states, priorG)
        
        linkSims = np.zeros((len(numDifferentLinks),))
        for n in range(len(numDifferentLinks)):
            different = numDifferentLinks[n]
            same = (expChildren[n]*2  - different) /2.0
            if (same >0 )& (different>0):
                linkDif = different - (1.0- 1.0/(same+different))
            else:
                linkDif = different
            linkSims[n]=linkDif

        ECafterLC = np.array(expChanges).copy()
        ECafterLC[numDifferentLinks == 0] = 0

        # linkSims = numDifferentLinks - ((expChildren*2-numDifferentLinks)/ numDifferentLinks)
        # linkSims[np.isnan(linkSims)] = 0
        # Plot
        N = 3 #Number of models to be tested
        rangeN = range(N)
        nodes = len(interventions)
        expGains = expGains/sum(expGains)
        expChanges = expChanges/sum(expChanges)
        expNeighbors = expNeighbors/sum(expNeighbors)
        expChildren = expChildren/sum(expChildren)
        linkSims = linkSims/sum(linkSims)
        ECafterLC = ECafterLC/sum(ECafterLC)
        numDifferentLinks = numDifferentLinks / sum(numDifferentLinks)


        predbyNode = [0]*nodes
        for n in range(nodes):
            thislist = [expGains[n],expChanges[n],numDifferentLinks[n]]
            thislist.reverse()
            predbyNode[n] =  thislist
        # pdb.set_trace()
        predbyNode = np.array(predbyNode)
        predbyNode[predbyNode == 0.0] = 0.005
        # numDifferentLinks[n]
        ax = fig.add_subplot( 4,round(numComparisons/4.0),comparisons.index(graphs)+1 )
        width = .9/nodes
        if threenodes == 0: 
            rects1 = ax.barh(rangeN,predbyNode[3], height = width-.01,color='black')

        rects2 = ax.barh(np.array(rangeN)+width,predbyNode[2],height = width-.01,color='black')
        rects3 = ax.barh(np.array(rangeN)+width*2,predbyNode[1],height = width-.01,color='black')
        rects4 = ax.barh(np.array(rangeN)+width*3,predbyNode[0],height = width-.01,color='black')
        # pdb.set_trace()
        ax.set_yticks( np.array(rangeN)+(width-0.01)*2 )
        ax.set_yticklabels( ['LC','EC','IG'] ) #
        #  ax.set_xlabel( 'Relative Weight' )
        # ax.set_xlabel( '' )
        ax.set_xlim(0,1)
        ax.set_title( graphs[0] + ' vs ' + graphs[1])
        # ax.legend( (rects1[0], rects2[0],rects3[0]), (interventions[:,0]),loc = 1 )
    plt.show()

plot_predictionsBycomparisonBWVert(paradigm, comparisonsSorted, discreteVals,priorG,likelihoods)





def plot_predictionsBycomparison(paradigm, comparisons, nodeNames, discreteVals,priorG,causalStrength):
    numComparisons = len(comparisons)
    fig = plt.figure()
    states = getStates(nodeNames,discreteVals)

    for graphs in comparisons:
        likelihoods = get_likelihoods(paradigm, graphs, nodeNames,discreteVals,states,causalStrength)
        infogainStats = optimal_intervention(states,graphs,0,nodeNames,discreteVals,likelihoods,priorG)
        # Get interventions with SOME expected information gain
        indGain = np.array(infogainStats[3]) > -1
        indGain = np.array(infogainStats[3])[:,1] == discreteVals[1]
        interventions = np.array(infogainStats[3])[indGain]
        expGains = np.array(infogainStats[2])[indGain]
        # Get number of predicted changes for those interventions
        expchangeStats = mostchange_intervention(states,graphs,0,nodeNames,discreteVals,likelihoods,priorG)
        expChanges = np.array(expchangeStats[2])[indGain]
        expChangesNAIVE = np.array(expchangeStats[1])[indGain]
        pdb.set_trace()
        #  Get link statistics
        [expChildren,expParents,expNeighbors,numDifferentLinks] = count_links(paradigm, graphs, discreteVals,nodeNames,causalStrength,states, priorG)

        # Plot
        N = 4 #Number of models to be tested
        rangeN = range(N)
        nodes = len(interventions)
        expGains = expGains/sum(expGains)
        expChanges = expChanges/sum(expChanges)
        expChangesNAIVE = expChangesNAIVE/sum(expChangesNAIVE)
        expNeighbors = expNeighbors/sum(expNeighbors)
        expChildren = expChildren/sum(expChildren)
        numDifferentLinks = numDifferentLinks / sum(numDifferentLinks)
        
        predbyNode = [0]*nodes
        for n in range(nodes):
            predbyNode[n] = [expGains[n],expChanges[n],expChildren[n],numDifferentLinks[n]]

        indsubplot = str(1)+str(numComparisons)+str((comparisons.index(graphs)+1))
        ax = fig.add_subplot( int(indsubplot) )
        width = .9/nodes
        rects1 = ax.bar(rangeN,predbyNode[0], width = width-.01,color='b')
        rects2 = ax.bar(np.array(rangeN)+width,predbyNode[1],width = width-.01,color='g')
        rects3 = ax.bar(np.array(rangeN)+width*2,predbyNode[2],width = width-.01,color='r')
        rects4 = ax.bar(np.array(rangeN)+width*3,predbyNode[3],width = width-.01,color='c')
        
        ax.set_xticks( np.array(rangeN) + (width*nodes/2) )
        ax.set_xticklabels( ['Expected\n Infogain','Expected no. of \n Changes','Causal Centrality','Link Comparison'] ) #
        ax.set_ylabel( 'Relative Weight' )
        # ax.set_xlabel( '' )
        ax.set_title( graphs[0] + ' vs ' + graphs[1])
        # ax.legend( (rects1[0], rects2[0],rects3[0]), (interventions[:,0]),loc = 1 )
    plt.show()

paradigm = 'onoff'
discreteVals = ['#993333','#339999']
nodeNames = ['N1','N2','N3','N4']
states = getStates(nodeNames,discreteVals)
priorG = [.5,.5]
causalStrength = .8
graphs =  ['LinktoCC','LinktoChain','Diamond','DiamondBottomChain','LinktoChain2','CC3','Chain4','RevChain4','CCChainMix']

comparisons = [['LinktoCC','LinktoChain'],['Diamond','DiamondBottomChain'], ['LinktoCC','LinktoCCRev'], ['LinktoChain','LinktoChain2'], ['CC3','Chain4'], ['Chain4','RevChain4'], ['CC3','CCChainMix'],['Chain4','ChainEndNode'],['ChainEndNode', 'LinktoCE']]
comparisons = [['LinktoCE','Chain4']]
plot_predictionsBycomparison(paradigm, comparisons, nodeNames, discreteVals,priorG,causalStrength)



# 
paradigm = 'hilo'
discreteVals = ['#993333','#339999']
nodeNames = ['N1','N2','N3']
states = getStates(nodeNames,discreteVals)
priorG = [.5]
causalStrength = .8
graphs = ['CC','CE','Chain','OneLink']
likelihoods = get_likelihoods(paradigm, graphs, nodeNames,discreteVals,states,causalStrength)
# [ [], expChangeNAIVE, expChange,interventions] = mostchange_intervention(states,graphs,0,nodeNames,discreteVals,likelihoods,priorG)
# indGain = np.array(interventions)[:,1] == discreteVals[1]
width = 1
fig = plt.figure()
for graph in graphs:
    print graph
    indsubplot =str(1)+str(len(graphs))+str((graphs.index(graph)+1))
    ax = fig.add_subplot( int(indsubplot) )
    likelihoods = get_likelihoods(paradigm, [graph], nodeNames,discreteVals,states,causalStrength)
    [ [], expChangeNAIVE, expChange,interventions] = mostchange_intervention(states,[graph],0,nodeNames,discreteVals,likelihoods,priorG)
    indGain = np.array(interventions)[:,1] == discreteVals[1]
    expchanges = np.array(expChange)[indGain]
    expChangesSM = [0]*3
    expchanges = np.array(expchanges+.5)
    for ec in range(len(expchanges)):
        expChangesSM[ec]  =  softMax(expchanges[ec],expchanges,2)
    if graph == 'CC':
        midnode = expChangesSM[1].copy()
        expChangesSM[1] = expChangesSM[0] + expChangesSM[2]
        expChangesSM[0] = midnode
        del expChangesSM[2]
    elif graph == 'CE':
        midnode = expChangesSM[1].copy()
        expChangesSM[0] = expChangesSM[0] + expChangesSM[2] 
        expChangesSM[1] = midnode
        del expChangesSM[2]


    if graph == 'CC' or graph =='CE':
        rangeN = np.array([0,1])
        width = 1.0*2.0/3
    else:
        rangeN = np.array([0,1,2])
        width = 1
    print expChangesSM
    ax.bar(rangeN,expChangesSM, color = 'black')
    ax.set_xticks( rangeN + (width/2.0) )
    ax.set_xticklabels('')
    ax.set_yticks([0,.5,1])
    ax.set_title( graph )
    ax.set_ylim(0,1)
plt.show()



# #########
varsByComp = pd.read_csv("varsByComp.csv")
comparisons = [['CC','CE'],['CC','CC1'], ['CC1','CE'], ['CE','CE1'],['CE','Chain'],['CE','ChaintoEnd'],['CE','ChainMidR'], ['CC','Chain'],['CC','ChaintoEnd'],['CC','ChainMidR'], ['Chain','ChaintoEnd'],['Chain','ChainMidR'],['Chain','ChainMidL'], ['Chain','ChainRev'],['Chain','ChainRevEnd'],['CC','OneLink21'], ['CC','OneLink13'], ['CC','OneLink12'], ['CE','OneLink21'], ['CE','OneLink13'], ['CE','OneLink12'], ['Chain','OneLink12'], ['Chain', 'OneLink13'], ['Chain', 'OneLink23'], ['Chain', 'OneLink21'], ['Chain','OneLink31'], ['Chain','OneLink32']]
comparisons.sort()

graphs = np.unique(np.array(comparisons)).tolist()

graphs.sort()

paradigm = 'onoff'
discreteVals = ['#993333','#339999']
nodeNames = ['N1','N2','N3']
states = getStates(nodeNames,discreteVals)
priorG = [0.5,0.5]
causalStrength = .8
likelihoods = get_likelihoods(paradigm, graphs, nodeNames,discreteVals,states,causalStrength)
indOnInts = np.array([False,True,False,True,False,True])
predsIG = []
predsPG = []
predsPGLong = np.array([])
for c in comparisons:
    normPG = np.array(possible_probgain(states1,c,0,nodeNames,discreteVals,likelihoods,priorG) )
    print(normPG)
    normPG = normPG/np.sum(normPG)
    predsPG.append( normPG[indOnInts] )
    predsPGLong = np.concatenate([predsPGLong,normPG[indOnInts]])

    normIG = np.array(possible_infogain(states1,c,0,nodeNames,discreteVals,likelihoods,priorG) )
    normIG = normIG/np.sum(normIG)
    predsIG.append( normIG[indOnInts] )

varsByComp["PG"] = predsPGLong
varsByComp.to_csv("varsByComp2.csv")
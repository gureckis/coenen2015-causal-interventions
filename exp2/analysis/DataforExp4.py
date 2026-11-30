import sys
sys.path.append("/Users/annacoenen/Dropbox/NYU/ActiveCausalLearning - GIT/AllExpCode")

from infogain import *
import os
os.chdir("/Users/annacoenen/Dropbox/NYU/ActiveCausalLearning - GIT/exp 4")



# fourNodeComps =[['CC4', 'CCChainMix'],['CC4', 'Chain4'], ['Chain4', 'ChainEndNode'], ['ChainEndNode', 'LinktoCE'], ['Diamond', 'DiamondBottomChain'], ['LinktoCC', 'Chain4'], ['LinktoCC', 'LinktoCCRev'], ['Chain4', 'LinktoChain2'], ['LinktoCCRev','Chain4'],['LinktoCE','FourOneLink43'], ['LinktoCC','DiamondBottomChain'],['Diamond','LinktoCC'],['LinktoChain2First','Chain4'],['LinktoChain2First','LinktoCC'],['LinktoChain2First','CCChainMix'],['DiamondBottomChain','FourOneLink42'],['LinktomidChain2First','ChainEndNode'],['LinktomidChain2First','LinktoCE'],['LinktomidChain2First','Chain4'], ['LinktoCE', 'Chain4']
# ]

fourNodeComps = [['TwoCC4', 'CCtoLinkRev'],
 ['TwoCC4', 'DiamondReverse'],
 ['TwoCC4', 'LinktoCCRev2'],
 ['TwoCC4', 'RevChain4'],
 ['CCtoLink', 'TwoCC4Rev'],
 ['CCtoLink', 'DiamondReverse'],
 ['CCtoLink', 'LinktoCCRev2'],
 ['CCtoLink', 'RevChain4'],
 ['Chain4', 'TwoCC4Rev'],
 ['Chain4', 'CCtoLinkRev'],
 ['Chain4', 'DiamondReverse'],
 ['Chain4', 'LinktoCCRev2'],
 ['Diamond', 'TwoCC4Rev'],
 ['Diamond', 'CCtoLinkRev'],
 ['Diamond', 'LinktoCCRev2'],
 ['Diamond', 'RevChain4'],
 ['LinktoCC', 'TwoCC4Rev'],
 ['LinktoCC', 'CCtoLinkRev'],
 ['LinktoCC', 'DiamondReverse'],
 ['LinktoCC', 'RevChain4']]


nodeNames1 = ['N1','N2','N3','N4']
graphs1 = np.unique(np.array(fourNodeComps)).tolist()
graphs1.append('DiamondReverse')
paradigm = 'onoff'
discreteVals = ['#993333','#339999']
states1 = getStates(nodeNames1,discreteVals)
priorG = [.5,.5]
causalStrength = .8

stateslist1 = [[]] * len(states1)
for s in range(len(states1)):
    stateslist1[s] = states1[s].values()

likelihoods = get_likelihoods(paradigm, graphs1, nodeNames1,discreteVals,states1,causalStrength)

graphsAllParents = [[]] * len(graphs1)
for g in graphs1: 
    print g
    [net,allParents] = build_graph(paradigm, discreteVals,g,nodeNames1,causalStrength,states1[0],{'nonode':[]})
    # parents = dict.fromkeys(allParents)
    # for p in parents.keys():
    graphsAllParents[graphs1.index(g)] = allParents


comparisons = [['CC','CE'],['CC','CC1'], ['CC1','CE'], ['CE','CE1'],['CE','Chain'],['CE','ChaintoEnd'],['CE','ChainMidR'], ['CC','Chain'],['CC','ChaintoEnd'],['CC','ChainMidR'], ['Chain','ChaintoEnd'],['Chain','ChainMidR'],['Chain','ChainMidL'], ['Chain','ChainRev'],['Chain','ChainRevEnd'],['CC','OneLink21'], ['CC','OneLink13'], ['CC','OneLink12'], ['CE','OneLink21'], ['CE','OneLink13'], ['CE','OneLink12'], ['Chain','OneLink12'], ['Chain', 'OneLink13'], ['Chain', 'OneLink23'], ['Chain', 'OneLink21'], ['Chain','OneLink31'], ['Chain','OneLink32']]
comparisons.sort()

# Get all three node networks that can discriminate between IG and PTS
threeindex = np.array([False if i in [0,1,2,7,14,16,22] else True for i in range(len(comparisons))])

# threeNodeComps = np.array(comparisons)[threeindex].tolist()
threeNodeComps = comparisons

threeNodeComps.sort()
graphs2 = np.unique(np.array(threeNodeComps)).tolist()
graphs2.sort()
nodeNames2 = ['N1','N2','N3']
paradigm = 'onoff'
discreteVals = ['#993333','#339999']
states2 = getStates(nodeNames2,discreteVals)
priorG = [.5,.5]
causalStrength = .8

stateslist2 = [[]] * len(states2)
for s in range(len(states2)):
    stateslist2[s] = states2[s].values()


likelihoods.update(get_likelihoods(paradigm, graphs2, nodeNames2,discreteVals,states2,causalStrength))

for g in graphs2:
    print g
    [net,allParents] = build_graph(paradigm, discreteVals,g,nodeNames2,causalStrength,states2[0],{'nonode':[]})
    # parents = dict.fromkeys(allParents)
    # for p in parents.keys():
    graphsAllParents.append(allParents)

pdb.set_trace()

graphs = graphs1 + graphs2
allcomparisons = fourNodeComps + list(threeNodeComps)


f = open('likelihoods.js','w')
f.write('var likelihoods = ' + str(json.dumps(likelihoods)))
f.write('; var nodeNames1 = ' + str(json.dumps(nodeNames1)))
f.write('; var nodeNames2 = ' + str(json.dumps(nodeNames2)))

f.write('; var colors = ' + str(json.dumps(discreteVals)))
f.write('; var states1 = ' + str(json.dumps(stateslist1)))
f.write('; var states2 = ' + str(json.dumps(stateslist2)))

f.write('; var parents = ' + str(json.dumps(graphsAllParents)))
f.write('; var comparisons = ' + str(json.dumps(allcomparisons)))
f.write('; var graphs = ' + str(json.dumps(graphs)))

f.close()
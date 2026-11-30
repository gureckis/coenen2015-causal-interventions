import sys
sys.path.append("/Users/annacoenen/Dropbox/NYU/ActiveCausalLearning - GIT/AllExpCode")

import infogain




nodeNames1 = ['N1','N2','N3','N4']
graphs1 =  ['Diamond','DiamondReverse','Chain4']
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
graphs2 = np.unique(np.array(comparisons)).tolist()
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

graphs = graphs1 + graphs2

G1 = [['CC','OneLink21'], ['CE','OneLink12'], ['Chain', 'OneLink21'], ['Chain','OneLink32'],['CC','CC1'], ['CC','Chain'],['Chain','ChainMidL'],['CE','Chain'],['Chain','ChaintoEnd']]
G2 = [['CC','OneLink13'],['CE','OneLink21'], ['Chain', 'OneLink13'],['Chain','OneLink31'] , ['CC1','CE'],['CC','ChainMidR'], ['CE','ChaintoEnd'],['CE','ChainMidR'],['Chain','ChainRev']]
G3 = [['CC','OneLink12'], ['CE','OneLink13'], ['Chain', 'OneLink23'], ['Chain','OneLink12'], ['CC','CE'],['CC','ChaintoEnd'],['CE','CE1'],['Chain','ChainMidR'],['Chain','ChainRevEnd']]


f = open('likelihoods.js','w')
f.write('var likelihoods = ' + str(json.dumps(likelihoods)))
f.write('; var nodeNames1 = ' + str(json.dumps(nodeNames1)))
f.write('; var nodeNames2 = ' + str(json.dumps(nodeNames2)))

f.write('; var colors = ' + str(json.dumps(discreteVals)))
f.write('; var states1 = ' + str(json.dumps(stateslist1)))
f.write('; var states2 = ' + str(json.dumps(stateslist2)))

f.write('; var parents = ' + str(json.dumps(graphsAllParents)))
f.write('; var comparisons = ' + str(json.dumps(comparisons)))
f.write('; var graphs = ' + str(json.dumps(graphs)))


f.write('; var comparisons1 = ' + str(json.dumps(G1)))
f.write('; var comparisons2 = ' + str(json.dumps(G2)))
f.write('; var comparisons3 = ' + str(json.dumps(G3)))

f.close()
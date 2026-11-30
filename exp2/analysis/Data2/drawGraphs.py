import sys
sys.path.append("/Users/annacoenen/Dropbox/NYU/ActiveCausalLearning - GIT/AllExpCode")

import os
os.chdir("/Users/annacoenen/Dropbox/NYU/ActiveCausalLearning - GIT/DrawGraphs")
os.environ['PATH'] = os.environ['PATH'] + ':/usr/texbin'

from matplotlib import rc
import numpy as np
from infogain import *

rc("font", family="serif", size=12)
rc("text", usetex=True)

import daft


nodeNames = ['N1','N2','N3','N4']
paradigm = 'onoff'
discreteVals = ['#993333','#339999']
states = getStates(nodeNames,discreteVals)
priorG = [.5,.5]
causalStrength = .8

# When three-Node NWs
nodeNames = ['N1','N2','N3']
paradigm = 'onoff'
discreteVals = ['#993333','#339999']
states = getStates(nodeNames,discreteVals)
priorG = [.5,.5]
causalStrength = .8



comparisons = fourNodeComps
allgraphs = np.unique(np.array(comparisons)).tolist()

# Get parent matrices 
graphsAllParents = [[]] * len(allgraphs)
for g in allgraphs: 
    print g
    [net,allParents] = build_graph(paradigm, discreteVals,g,nodeNames,causalStrength,states[0],{'nonode':[]})
    # parents = dict.fromkeys(allParents)
    # for p in parents.keys():
    graphsAllParents[allgraphs.index(g)] = allParents




# Overall dimensions
ncomps = len(comparisons)
ncols = 7.0
nrows = np.ceil(ncomps / ncols)


# size of the grid for each individual graph
xstep = 3 
ystep = 4

pgm = daft.PGM([ncols * xstep * 2 +7,nrows*ystep], node_unit=1.3,origin=[0, 0],line_width=4)

# Starting offset on x and y
yoff = nrows*ystep #start at the top
xoff = 0 #start on the right

# Initialize node Ids
count = 0 
for graphs in comparisons:
	if comparisons.index(graphs)%ncols ==0:
		yoff = yoff - ystep
		xoff = 0
	for graph in graphs:
		print graph
		parentMat = graphsAllParents[allgraphs.index(graph)]
		
		identifiers = [n + str(count) for n in nodeNames]

		pgm.add_node(daft.Node(identifiers[0], r"", xoff+2, yoff+3,  observed=True))
		pgm.add_node(daft.Node(identifiers[1], r"", xoff+1, yoff+2, observed=True))
		pgm.add_node(daft.Node(identifiers[2], r"", xoff+3, yoff+2, observed=True))
		# pgm.add_node(daft.Node(identifiers[3], r"", xoff+2, yoff+1, observed=True))
		

		for n in identifiers:
			parents = parentMat[n[0:2]]
			for p in parents:
				pgm.add_edge(p+str(count), n)

		xoff = xoff + xstep
		count = count + 1

	# Add title
	pgm.add_node(daft.Node(count+1, r""+str(comparisons.index(graphs)), xoff-2.5, yoff+4, plot_params = {'edgecolor': 'white','facecolor':'white'}))

	xoff = xoff + 1 #Distance between comparisons

pgm.render()
pgm.figure.savefig("wordy.pdf")
pgm.figure.savefig("wordy.png", dpi=150)

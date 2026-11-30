    #  using instructions from: http://www.rmunn.com/sqlalchemy-tutorial/tutorial.html
import pdb
from sqlalchemy import *
import csv
import numpy as np
import scipy as sp
from infogain import *
import pandas as pd
import math
import pickle
from random import choice



def getData(version, comparisons):
    versionname = ''.join(map(str,version))
    discreteVals = ["#993333","#339999"]
    nodeNames1 = ['N1','N2','N3','N4']
    nodeNames2 = ['N1','N2','N3']
    causalStrength = 0.8
    states1 = getStates(nodeNames1, discreteVals)
    states2 = getStates(nodeNames2, discreteVals)
    paradigm ='onoff'

    dburl = "mysql://USER:PASSWORD@gureckislab.org/mt_experiments"
    columnname = 'datastring'
    tablename = 'activecausal_v0'

    # boilerplate
    engine = create_engine(dburl)
    metadata = MetaData()
    metadata.bind = engine
    # participantsdb=loaddata(engine, metadata)
    table = Table(tablename, metadata, autoload=True)
    # maknig a query and looping through
    s=table.select()
    rs = s.execute()
    # Get data
    mystring = ""
    for row in rs:
        if (row['status'] >3) and (row['status'] <6) and (row['version'] in version):
            mystring += row[columnname]
    mystring = mystring.replace('\r','')
    mystring = mystring.replace('postquestionnaireage:','postquestionnaire,age,')
    mystring = mystring.replace('postquestionnaireeducation:','postquestionnaire,education,')
    mystring = mystring.replace('postquestionnairegender:','postquestionnaire,gender,')
    mystring = mystring.replace('postquestionnaireengagement:','postquestionnaire,engagement,')
    mystring = mystring.replace('postquestionnairedifficulty:','postquestionnaire,difficulty,')
    mystring = mystring.replace('postquestionnairephysicalaids:','postquestionnaire,physicalaids,')
    mystring = mystring.replace('postquestionnairehowtoimprove','postquestionnaire,howtoimprove,')
    mystring = mystring.replace('postquestionnairestrategy','postquestionnaire,strategy,')
    mystring = mystring.replace('postquestionnairechangingstrategy','postquestionnaire,changingstrategy,')
    mystring = mystring.replace('postquestionnairecontinue','postquestionnaire,continue,')



    #  remove line break at the endof the data (if existing)
    if mystring[len(mystring)-1:] == '\n':
        mystring = mystring[0:len(mystring)-2]



    # Add subject number before each row and write as csv file
    datarows =mystring.split('\n')
    subjectno = 0
    assignmentid = datarows[0][:29]

    for row in range(len(datarows)):
        if row != len(datarows)-1:
            if (datarows[row][:29] != assignmentid) & (datarows[row][:29] == datarows[row+1][:29]):
                subjectno = subjectno + 1
                assignmentid = datarows[row][:29]
                # print assignmentid
            datarows[row] = str(subjectno) + ',' + datarows[row]


    numsubjects = subjectno + 1

    # Write to file
    f = open('datastring'+versionname+'.csv','w')
    f.write(('\n').join(datarows))



    # Put data in nested list and split up by section of the experiment
    alldata = ['.']*len(datarows)
    for row in range(len(datarows)):
    	# print row
    	numcols = len(datarows[row].split(','))
    	alldata[row] = datarows[row].split(',')

    start = []
    trials = []
    blocks = []
    training = []
    instructions = []
    postquest = []
    time = []


    for row in range(len(datarows)):
        if len(alldata[row]) >= 4:
            if alldata[row][3] == 'start':
                start.append(alldata[row])
            if alldata[row][3] == 'task':
                trials.append(alldata[row])
            elif alldata[row][3] == 'blockend':
                blocks.append(alldata[row])
            elif alldata[row][3] == 'training':
                training.append(alldata[row])
            try:
                if alldata[row][3][:len('postquestionnaire')] == 'postquestionnaire':
                    postquest.append(alldata[row])
            except:
                print alldata[row]
            # if alldata[row][3] == 'end':
            #     time.append(alldata[row])



    def array_tostring(data):
        rows = []
        for r in range(len(data)):
            for c in range(len(data[r])): 
                data[r][c] = str(data[r][c])
            rows.append(','.join(data[r]))
        return (' \n').join(rows)

    f = open('trials'+versionname+'.csv','w')
    f.write(array_tostring(trials))
    f = open('blocks'+versionname+'.csv','w')
    f.write(array_tostring(blocks))
    f = open('training'+versionname+'.csv','w')
    f.write(array_tostring(training))
    f = open('training'+versionname+'.csv','w')
    f.write(array_tostring(training))
    f = open('postquest'+versionname+'.csv','w')
    f.write(array_tostring(postquest))

    #  Head for pandas dataframes
    trialHead = ['subjectno','assignmentid','cond','part','hyp1','hyp2','graph','blockno','trialno','newn1','newn2','newn3','newn4','intervention','intnode','rt','rtbefnew']
    blockHead = ['subjectno','assignmentid','cond','part','hyp1','hyp2','graph','blockno','posn1','posn2','posn3','posn4','posn5','confidence','hypselected','tfromstart']
    #  Read data into dfs
    trials = pd.read_csv('trials'+versionname+'.csv', names = trialHead,index_col=False)
    blocks = pd.read_csv('blocks'+versionname+'.csv',names = blockHead,index_col=False)
    # training = pd.read_csv('training'+versionname+'.csv',index_col=False)
    # postquest = pd.read_csv("postquest.csv")

    # Set simple index (row numbers)
    trials['index'] = range(len(trials))
    trials.set_index('index')
    blocks['index'] = range(len(blocks))
    trials.set_index('index')
    # training['index'] = range(len(training))
    # training.set_index('index')

    # Add block correct to blocks and trials
    blocks['correct'] = blocks['graph'] == blocks['hypselected']
    trials['correct'] = 0
    trials['position'] = 0

    # Add position of nodes on screen (positions variable is order of nodenames from left to right (from svg file))
    #  Note: first entry correspond to leftmost Node 
    #Positions for experiment1: positions = ['posn5', 'posn1','posn4','posn3','posn2']
    positions = ['posn5', 'posn1','posn2','posn3','posn4']
    print positions
    for i, row in trials.iterrows():
        indexblock = (blocks['subjectno']== trials['subjectno'][i]) & (blocks['blockno']== trials['blockno'][i])
        blockdata = blocks[indexblock]
        posdata = np.array(blockdata[positions])
        posdata = posdata[posdata!='noNode']
        # print posdata,trials['intnode'][i]
        if len(posdata)>4:
            print 'there\'s a problem, too many nodes for determining positions'
            pdb.set_trace()
        trials['position'][i] = np.where(posdata==trials['intnode'][i])[0]
        trials['correct'][i] = blocks[(blocks['subjectno']== trials['subjectno'][i]) & (blocks['blockno']== trials['blockno'][i])]['correct']
     

    # comparisons =[['Diamond','DiamondReverse'],['LinktoCC', 'LinktoChain'],['Diamond', 'DiamondBottomChain'],['LinktoCC', 'LinktoCCRev'],['LinktoChain', 'LinktoChain2'],['CC3', 'Chain4'],['Chain4', 'RevChain4'],['CC3', 'CCChainMix'],['Chain4', 'ChainEndNode'],['ChainEndNode', 'LinktoCE'],['CC','CE'],['Chain','ChainRev'],['CE','Chain'],['CC','Chain']]
    # 4 node graphs
    graphs1 =  ['LinktoCC','LinktoChain','Diamond','DiamondBottomChain','LinktoChain2','CC3','Chain4','RevChain4','CCChainMix','LinktoCCRev','ChainEndNode','LinktoCE','DiamondReverse']
    # 3 node graphs
    graphs2 =  ['CC','CC1','CE','CE1','Chain','ChainMidL','ChainMidR','ChainRev','ChainRevEnd','ChaintoEnd','OneLink12','OneLink13','OneLink21','OneLink23','OneLink31','OneLink32']
    # Likelihoods of all graphs
    likelihoods = get_likelihoods(paradigm,graphs1, nodeNames1,discreteVals,states1,causalStrength)
    likelihoods.update(get_likelihoods(paradigm, graphs2, nodeNames2,discreteVals,states2,causalStrength))



    # Add infogain statistics to trials 
    trials['comparisontype'] = ''
    trials['infogain'] = 0.0
    trials['newprior'] = 0.0
    trials['expinfogain'] = 0.0
    trials['maxinfogain'] = 0.0
    trials['infogainNAIVE'] = 0.0
    trials['expinfogainNAIVE'] = 0.0
    trials['optimalintnode'] = ''
    trials['optimalintstate'] = ''
    trials['iprevState'] = 0
    trials['icurrentState'] = 0

    if 5 in version:
        trials['group'] = 0


    intnames = []
    for n in range(len(nodeNames1)):
        for i in range(len(discreteVals)):
            intname = nodeNames1[n] + discreteVals[i]
            intnames.append(intname)
            trials[intname] = 0.0


    for i in range(len(trials)):
        if (trials['graph'][i] in graphs2):
            threenodes = 1
            nodeNames = nodeNames2
            states = states2
            alloff = [discreteVals[0]]*3
        else:
            threenodes = 0
            nodeNames = nodeNames1
            states = states1
            alloff = [discreteVals[0]]*4

        comptype = sorted([trials['hyp1'][i],trials['hyp2'][i]])
        trials['comparisontype'][i] = comptype[0]+' vs. '+comptype[1]



        intnode = trials['intnode'][i]
        intcolor = trials['intervention'][i]
        graphs = [trials['hyp1'][i], trials['hyp2'][i]]
        # likelihoods = get_likelihoods(paradigm,graphs, nodeNames,discreteVals,states,causalStrength)

        if (trials['trialno'][i] == 1) | (trials['cond'][i] != 'temporal'): # In the first trial or non-temporal condition
            state = alloff # Previous state was all red
        else:
            if threenodes == 1:
                state = trials.ix[i-1,['newn1','newn2','newn3']] # previous state is new state from previous trial
            else:
                state = trials.ix[i-1,['newn1','newn2','newn3','newn4']] # previous state is new state from previous trial

        if (trials['trialno'][i] ==  1): # In first trial of this block
            priorG = [1.0/len( graphs )]*len( graphs ) #  equal priors
        else:
            # Otherwise prior has changed
            priorFirst = trials['newprior'][i-1]
            priorG = [priorFirst,1-priorFirst] 


        fullstate = dict.fromkeys(states[0])
        newstate = dict.fromkeys(states[0])
        ind = 0
        for n in nodeNames: 
            fullstate[n] = state[ind]
            newstate[n] =  trials.ix[i,['newn1','newn2','newn3','newn4']][ind]
            ind += 1
        iprevState = states.index( fullstate )
        icurrentState = states.index( newstate )
        trials['iprevState'] = iprevState
        trials['icurrentState'] = icurrentState

        if priorG == [1,0]:
            priorG  = [0.99,01]
        elif priorG == [0,1]:
            priorG = [0.01,0.99]

        # Get expected and real information gain stats from this trials 
        infogainstats = information_gain(states,graphs,iprevState, icurrentState, intnode, intcolor,likelihoods, priorG)
        trials['expinfogain'][i] = infogainstats[0]
        trials['infogain'][i] = infogainstats[1]
        trials['newprior'][i] = infogainstats[2][0]

        optimalStats = optimal_intervention(states,graphs,iprevState,nodeNames,discreteVals,likelihoods,[1.0/len( graphs )]*len( graphs ))
        possibleInfogain = optimalStats[1]
        trials['maxinfogain'][i] = optimalStats[1]
        trials['optimalintnode'][i] = optimalStats[0][0]
        trials['optimalintstate'][i] = optimalStats[0][1]
        trials.ix[i,intnames] = optimalStats[2]

        # trials['propoptimalavg'][i] =  sum(np.around(np.array(possibleInfogain),5) == np.around(max(possibleInfogain),5))/len(possibleInfogain)
        # trials['propuselessavg'][i] =  sum(np.around(np.array(trials['maxinfogain'][i]),1) == -1.0)/float(len(trials['maxinfogain'][i]))

        # Assuming prior stays equal, get naive information gain (expected and real)
        infogainstatsNAIVE = information_gain(states,graphs,iprevState, icurrentState, intnode, intcolor,likelihoods, [1.0/len( graphs )]*len( graphs ))
        trials['expinfogainNAIVE'][i] = infogainstatsNAIVE[0]
        trials['infogainNAIVE'][i] = infogainstatsNAIVE[1]



    # Add missed infogain to trials
    trials['missedinfogain'] = trials['expinfogainNAIVE'] - trials['maxinfogain']


    # Add averages to blocks
    blocks['avgexpinfogain'] = 0.0
    blocks['avgexpinfogainNAIVE'] = 0.0
    blocks['avgmissedinfogain'] = 0.0
    blocks['endprior'] = 0.0
    blocks['errorfromlearned'] = 0.0
    blocks['normconfidence'] = 0.0

    # Some participants guessed without making intervention: drop these later (Note: force one intervention next time?)
    todrop = []
    for i,row in blocks.iterrows():
        index = (trials['subjectno']==blocks['subjectno'][i]) & (trials['blockno']==blocks['blockno'][i])
        if sum(index == True)>0:        
            blocks['avgexpinfogain'][i] = np.mean(trials['expinfogain'][index])
            blocks['avgmissedinfogain'][i] = np.mean(trials['missedinfogain'][index])
            blocks['avgexpinfogainNAIVE'][i] = np.mean(trials['expinfogainNAIVE'][index])
            priors =  trials['newprior'][index].tolist()
            blocks['endprior'][i] = priors[-1]
            # print len(trials['newprior'][index])
            thissubject = blocks['subjectno'][i]
            thismean = blocks['confidence'][blocks['subjectno']==thissubject].mean()
            thisstd = blocks['confidence'][blocks['subjectno']==thissubject].std()
            blocks['normconfidence'][i] = (blocks['confidence'][i] - thismean)/thisstd
        else:
            todrop.append(blocks['subjectno'][i])
            blocks['avgexpinfogain'][i] ='NaN'
            blocks['avgexpinfogainNAIVE'][i] ='NaN'
            blocks['avgmissedinfogain'][i] ='NaN'
            blocks['endprior'][i] = 0.5

    for s in todrop:
        trials = trials[trials['subjectno']!=s]
        blocks = blocks[blocks['subjectno']!=s]
            # print 'subject ',blocks['subjectno'][i],' skipped a block'



    blocks['errorfromlearned'] = (blocks['correct'] == False) & ((blocks['endprior'] == 1) | (blocks['endprior'] ==0 ))
    blocks['certainty'] = abs(.5 - (blocks['endprior'] == 1))


    print 'building subjects'
    # ######## get subject info
    numsubjects = len(blocks['subjectno'].unique())

    # Re-write subjects df
    def build_subjects( blocks, trials, numsubjects, numblocks):
        # Add info to subject data
        subjects = pd.DataFrame({'subjectno': blocks['subjectno'].unique()})
        subjects['condition'] = 'NaN'
        subjects['avgcorrect'] = 0.0
        subjects['avgtrialsperblock'] = 0.0
        subjects['avgexpinfogain'] = 0.0
        subjects['avgexpinfogainNAIVE'] = 0.0
        subjects['avginfogain'] = 0.0
        subjects['avginfogainNAIVE'] = 0.0
        subjects['avgemissedinfogain'] = 0.0
        subjects['avgmissedinfogaint1'] = 0.0
        subjects['proportionoptimal'] = 0.0
        subjects['proportionoptimalt1'] = 0.0
        subjects['proportionuseless'] = 0.0
        subjects['avgerrorfromlearned'] = 0.0
        subjects['avgcertainty'] = 0.0
        subjects['avgconfidence'] = 0.0


        
        for i,row in subjects.iterrows():
            noTrials = sum(trials['subjectno']==subjects['subjectno'][i])
            index = blocks['subjectno'] == subjects['subjectno'][i]
            if blocks['cond'][index].unique().size ==0:
                        pdb.set_trace()

            subjects['condition'][i] = blocks['cond'][index].unique()[0]
            subjects['avgcorrect'][i] = sum(blocks['correct'][blocks['subjectno']==subjects['subjectno'][i]])/numblocks
            subjects['avgerrorfromlearned'][i] = sum(blocks['errorfromlearned'][blocks['subjectno']==subjects['subjectno'][i]])/numblocks
            certainty = np.abs((0.5-np.array(blocks['endprior'][index]))*2)
            subjects['avgcertainty'][i] = np.mean(certainty)
            subjects['avgtrialsperblock'][i] = float(len(trials['subjectno'][trials['subjectno']== subjects['subjectno'][i]]))/numblocks
            subjects['avgexpinfogain'][i] = np.mean(trials['expinfogain'][trials['subjectno']==subjects['subjectno'][i]])
            subjects['avgexpinfogainNAIVE'][i] = np.mean(trials['expinfogainNAIVE'][trials['subjectno']==subjects['subjectno'][i]])
            subjects['avginfogain'][i] = np.mean(trials['infogain'][trials['subjectno']==subjects['subjectno'][i]])
            subjects['avginfogainNAIVE'][i] = np.mean(trials['infogainNAIVE'][trials['subjectno']==subjects['subjectno'][i]])
            subjects['avgemissedinfogain'][i] = np.mean(trials['missedinfogain'][trials['subjectno']==subjects['subjectno'][i]])
            subjects['avgmissedinfogaint1'][i] = np.mean(trials['missedinfogain'][(trials['subjectno']==subjects['subjectno'][i]) & (trials['trialno']==1)])
            subjects['proportionoptimalt1'][i] = float(sum(trials['missedinfogain'][(trials['subjectno']==subjects['subjectno'][i]) & (trials['trialno']==1)]>=-0.0001)/numblocks)
            subjects['avgconfidence'][i] = np.mean(blocks['confidence'][index])
            if noTrials>0:
                subjects['proportionoptimal'][i] = float(sum(trials['missedinfogain'][trials['subjectno']==subjects['subjectno'][i]]>=-0.0001))/noTrials
                subjects['proportionuseless'][i] = float(sum(trials['expinfogainNAIVE'][trials['subjectno']==subjects['subjectno'][i]]<=-1))/noTrials

        return subjects


    numblocks = max(blocks['blockno'])-2
    # Filter to exclude the first two blocks
    blocksfiltered = blocks[blocks.columns][blocks['blockno']>=3]
    trialsfiltered = trials[trials.columns][trials['blockno']>=3]
    subjectsfiltered = build_subjects( blocksfiltered, trialsfiltered, numsubjects, numblocks)


    # blocksfiltered =blocksfiltered.reindex(range(len(blocksfiltered)))
    # trialsfiltered = trialsfiltered.reindex(range(len(trialsfiltered)))

    # Write to csv 
    trialsfiltered.to_csv('trialdata'+versionname+'.csv')
    blocksfiltered.to_csv('blockdata'+versionname+'.csv')
    subjectsfiltered.to_csv('subjectsdata'+versionname+'.csv')



    # Write to pickle file
    pickle.dump( trialsfiltered, open( "trialsfiltered"+versionname+".p", "wb" ) )
    pickle.dump( blocksfiltered, open( "blocksfiltered"+versionname+".p", "wb" ) )
    pickle.dump( subjectsfiltered, open( "subjectsfiltered"+versionname+".p", "wb" ) )





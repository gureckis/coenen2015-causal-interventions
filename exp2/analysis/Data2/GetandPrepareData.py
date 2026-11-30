import sys
sys.path.append("/Users/annacoenen/Dropbox/NYU/ActiveCausalLearning - GIT/AllExpCode")
sys.path.append("/Users/anna/Desktop/Dropbox/NYU/ActiveCausalLearning - GIT/AllExpCode")

import os
os.chdir("/Users/annacoenen/Dropbox/NYU/ActiveCausalLearning - GIT/exp 4/Data2")
os.chdir("/Users/anna/Desktop/Dropbox/NYU/ActiveCausalLearning - GIT/exp 4/Data")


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



dburl = "mysql://USER:PASSWORD@gureckislab.org/mt_experiments"
columnname = 'datastring'
tablename = 'activecausal_v1'
versionname = ''
# boilerplate
engine = create_engine(dburl)
metadata = MetaData()
metadata.bind = engine
# participantsdb=loaddata(engine, metadata)
table = Table(tablename, metadata, autoload=True)
# maknig a query and looping through
s=table.select()
rs = s.execute()

exclude = ['REDACTED_ID']
data = np.array([])
for row in rs:
    if (row['status'] >2) and (row['status'] <6) and (row['codeversion'] =='2.0') and (row['workerid'] not in  exclude ):
        # print row
        data = np.append(data,row[columnname])



# Get data for each subject
dstring = ''
questList = []
for d in range(len(data)):
    print d
    dstring +=  json.loads(data[d])['data']
    questList.append(json.loads(data[d])['questiondata'])

    # dstring = dstring.replace('\n',',')

datarows = dstring.split('\n')

# Put questionnaire data in to df
questData = pd.DataFrame(questList)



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


f = open('test.csv','w')
f.write(('\n').join(datarows))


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
        if alldata[row][5] == 'start':
            start.append(alldata[row])
        if alldata[row][5] == 'task':
            trials.append(alldata[row])
        elif alldata[row][5] == 'blockend':
            blocks.append(alldata[row])
        elif alldata[row][5] == 'training':
            training.append(alldata[row])
        try:
            if alldata[row][5][:len('postquestionnaire')] == 'postquestionnaire':
                postquest.append(alldata[row])
        except:
            print alldata[row]
        # if alldata[row][3] == 'end':
        #     time.append(alldata[row])



#  Head for pandas dataframes
trialHead = ['subjectno','uniqueid','psiturknum','cond', 'id', 'part','hyp1','hyp2','graph','blockno','trialno','newn1','newn2','newn3','newn4','intervention','intnode','rt','rtbefnew']
blockHead = ['subjectno','uniqueid','psiturknum','cond', 'id','part','hyp1','hyp2','graph','blockno','posn1','posn2','posn3','posn4','posn5','confidence','hypselected','tfromstart']
#  Read data into dfs

#  Write to csv
pd.DataFrame(trials,columns = trialHead).to_csv("trials.csv")
pd.DataFrame(blocks,columns = blockHead).to_csv("blocks.csv")

# And reopen (better to detect datatypes automatically)
trials = pd.read_csv('trials'+versionname+'.csv')
blocks = pd.read_csv('blocks'+versionname+'.csv')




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
    print trials['subjectno'][i]
    blockdata = blocks[indexblock]
    posdata = np.array(blockdata[positions])
    posdata = posdata[posdata!='noNode']
    # print posdata,trials['intnode'][i]
    if len(posdata)>4:
        print 'there\'s a problem, too many nodes for determining positions'
        pdb.set_trace()
    trials['position'][i] = np.where(posdata==trials['intnode'][i])[0]
    trials['correct'][i] = blocks[(blocks['subjectno']== trials['subjectno'][i]) & (blocks['blockno']== trials['blockno'][i])]['correct']


# 
comparisons = [['CC','CE'],['CC','CC1'], ['CC1','CE'], ['CE','CE1'],['CE','Chain'],['CE','ChaintoEnd'],['CE','ChainMidR'], ['CC','Chain'],['CC','ChaintoEnd'],['CC','ChainMidR'], ['Chain','ChaintoEnd'],['Chain','ChainMidR'],['Chain','ChainMidL'], ['Chain','ChainRev'],['Chain','ChainRevEnd'],['CC','OneLink21'], ['CC','OneLink13'], ['CC','OneLink12'], ['CE','OneLink21'], ['CE','OneLink13'], ['CE','OneLink12'], ['Chain','OneLink12'], ['Chain', 'OneLink13'], ['Chain', 'OneLink23'], ['Chain', 'OneLink21'], ['Chain','OneLink31'], ['Chain','OneLink32']]
comparisons.sort()
compNames = [x[0]+' vs. '+x[1] for x in comparisons]


trials['comparisontype'] = ''
for i,row in trials.iterrows():
    comp = sorted([trials['hyp1'][i],trials['hyp2'][i]])
    if comp in comparisons:
        trials['comparisontype'][i] = comp[0]+" vs. "+comp[1]



def build_subjects( blocks, trials, numsubjects, numblocks):
    # Add info to subject data
    subjects = pd.DataFrame({'subjectno': blocks['subjectno'].unique()})
    subjects['condition'] = 'NaN'
    subjects['avgcorrect'] = 0.0
    subjects['avgtrialsperblock'] = 0.0
    # subjects['avgexpinfogain'] = 0.0
    # subjects['avgexpinfogainNAIVE'] = 0.0
    # subjects['avginfogain'] = 0.0
    # subjects['avginfogainNAIVE'] = 0.0
    # subjects['avgemissedinfogain'] = 0.0
    # subjects['avgmissedinfogaint1'] = 0.0
    # subjects['proportionoptimal'] = 0.0
    # subjects['proportionoptimalt1'] = 0.0
    # subjects['proportionuseless'] = 0.0
    # subjects['avgerrorfromlearned'] = 0.0
    # subjects['avgcertainty'] = 0.0
    subjects['avgconfidence'] = 0.0


    
    for i,row in subjects.iterrows():
        noTrials = sum(trials['subjectno']==subjects['subjectno'][i])
        index = blocks['subjectno'] == subjects['subjectno'][i]
        if blocks['cond'][index].unique().size ==0:
                    pdb.set_trace()

        subjects['condition'][i] = blocks['cond'][index].unique()[0]
        subjects['avgcorrect'][i] = sum(blocks['correct'][blocks['subjectno']==subjects['subjectno'][i]])/numblocks
        # subjects['avgerrorfromlearned'][i] = sum(blocks['errorfromlearned'][blocks['subjectno']==subjects['subjectno'][i]])/numblocks
        # certainty = np.abs((0.5-np.array(blocks['endprior'][index]))*2)
        # subjects['avgcertainty'][i] = np.mean(certainty)
        subjects['avgtrialsperblock'][i] = float(len(trials['subjectno'][trials['subjectno']== subjects['subjectno'][i]]))/numblocks
        # subjects['avgexpinfogain'][i] = np.mean(trials['expinfogain'][trials['subjectno']==subjects['subjectno'][i]])
        # subjects['avgexpinfogainNAIVE'][i] = np.mean(trials['expinfogainNAIVE'][trials['subjectno']==subjects['subjectno'][i]])
        # subjects['avginfogain'][i] = np.mean(trials['infogain'][trials['subjectno']==subjects['subjectno'][i]])
        # subjects['avginfogainNAIVE'][i] = np.mean(trials['infogainNAIVE'][trials['subjectno']==subjects['subjectno'][i]])
        # subjects['avgemissedinfogain'][i] = np.mean(trials['missedinfogain'][trials['subjectno']==subjects['subjectno'][i]])
        # subjects['avgmissedinfogaint1'][i] = np.mean(trials['missedinfogain'][(trials['subjectno']==subjects['subjectno'][i]) & (trials['trialno']==1)])
        # subjects['proportionoptimalt1'][i] = float(sum(trials['missedinfogain'][(trials['subjectno']==subjects['subjectno'][i]) & (trials['trialno']==1)]>=-0.0001)/numblocks)
        subjects['avgconfidence'][i] = np.mean(blocks['confidence'][index])
        # if noTrials>0:
        #     subjects['proportionoptimal'][i] = float(sum(trials['missedinfogain'][trials['subjectno']==subjects['subjectno'][i]]>=-0.0001))/noTrials
        #     subjects['proportionuseless'][i] = float(sum(trials['expinfogainNAIVE'][trials['subjectno']==subjects['subjectno'][i]]<=-1))/noTrials

    return subjects

numblocks = 40.0
blocks = blocks[blocks.columns][blocks['blockno']>=3]
trials = trials[trials.columns][trials['blockno']>=3]
subjects = build_subjects( blocks, trials, numsubjects, numblocks)
#  Write to csv
trials.to_csv("trials.csv")
blocks.to_csv("blocks.csv")
subjects.to_csv("subjects.csv")
questData.to_csv("questionnaire.csv")

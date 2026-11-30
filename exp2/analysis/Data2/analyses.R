setwd("/Users/annacoenen/Dropbox/NYU/ActiveCausalLearning - GIT/exp 4/Data2")
setwd("/Users/gureckisadmin/Dropbox/NYU/ActiveCausalLearning - GIT/exp 4/Data2")

trialdata = read.csv("trials.csv")
blockdata = read.csv("blocks.csv")
subjectdata = read.csv("subjects.csv")
varsByComp = read.csv("varsByComp.csv")
varsByComp = varsByComp[order(varsByComp$Comparisontype ), ]
# NodeUncertainty = read.csv("NodeUncertainty.csv")
# numlinks  = NodeUncertainty$numlinks

numsubjects = max(trialdata$subjectno)+1

library(ggplot2)
library(reshape2)
library(MASS)
library(Hmisc)
library(plyr)



softmax = function( val, vals,temp ) {
	return ((exp(val/temp))/sum(exp(vals/temp)))
}

allnodes =c("N1","N2","N3")

blockdata$correct = as.numeric(blockdata$correct) -1
subjectdata$avgcorrect = tapply(blockdata$correct,list(blockdata$subjectno),mean)
blockdata$time = cut(blockdata$blockno, breaks=c(2,11,20,29), labels=c('early','middle','late'))
blockdata$numtrials = c(tapply(trialdata$trialno, list(trialdata$blockno,trialdata$subjectno),max))

# subjectdata$PropProceededRat = 0
# subjectdata$NumUnanimous = 0


# for (i in 0:max(trialdata$subjectno)){
# 	thisInd = (trialdata$subjectno == i) & (trialdata$trialno == 1) & (trialdata$newprior==1)
# 	thisIndNum = which(thisInd == TRUE)
# 	nextIndNum = thisIndNum +1
# 	numUnanimous = sum(thisInd)
# 	numProceeded = sum( trialdata[thisInd,]$blockno < trialdata[nextIndNum,]$blockno)
# 	if(numUnanimous>0){
# 		subjectdata[subjectdata$subjectno ==i,]$PropProceededRat = numProceeded/numUnanimous
# 	}
# }

# subjectdata$PropProceededIrrat = 0
# for (i in 0:max(trialdata$subjectno)){
# 	thisInd = (trialdata$subjectno == i) & (trialdata$trialno == 1) & (trialdata$newprior<1)
# 	thisIndNum = which(thisInd == TRUE)
# 	nextIndNum = thisIndNum +1
# 	numUncertain = sum(thisInd)
# 	numProceeded = sum( trialdata[thisInd,]$blockno < trialdata[nextIndNum,]$blockno)
# 	if(numUncertain>0){
# 		subjectdata[subjectdata$subjectno ==i,]$PropProceededIrrat = numProceeded/numUncertain
# 	}
# }
	

# subjectdata$StopIfConfirmed= 0
# for (i in 0:max(trialdata$subjectno)){
# 	thisInd = (trialdata$subjectno == i) & (trialdata$trialno == 1)

# 	thisIndNum = which(thisInd == TRUE)
# 	nextIndNum = thisIndNum +1
# 	numUncertain = sum(thisInd)
# 	numProceeded = sum( trialdata[thisInd,]$blockno < trialdata[nextIndNum,]$blockno)
# 	if(numUncertain>0){
# 		subjectdata[subjectdata$subjectno ==i,]$PropProceededIrrat = numProceeded/numUncertain
# 	}
# }

# subjectdata$IGStopping = subjectdata$PropProceededRat/subjectdata$PropProceededIrrat



# avgConfidence = tapply(blockdata$confidence,list(blockdata$subjectno),mean)
# sdConfidence = tapply(blockdata$confidence,list(blockdata$subjectno),sd)
# sdConfidence[sdConfidence==0] = NA

# #  Get z-score confidence
# for (i in 1:nrow(blockdata)){
# 	isubj = blockdata[i,]$subjectno
# 	blockdata[i,]$normconfidence = (blockdata[i,]$confidence - avgConfidence[toString(isubj)])/sdConfidence[toString(isubj)]
# }

# comparisons = levels(varsByComp$Comparisontype)




#######################################################
############ Descriptives ############
#######################################################

# Get accuracy across blocks
thisInd = blockdata$blockno<=22
blockacc = tapply(blockdata[thisInd,]$correct, list(blockdata[thisInd,]$blockno), mean)
plot(blockacc)


test = glm(correct~blockno+as.factor(subjectno),data = blockdata[thisInd,], family=binomial())
summary(test)

blocks = 1:length(blockacc)
test = lm(blockacc~blocks)
summary(test)


ind = trialdata$trialno == 1 & trialdata$blockno <= 22
trialdataFirst = trialdata[ind,]
accFirst = mean(trialdataFirst$correct)


ind = trialdata$trialno == 1 & trialdata$blockno > 22
trialdata = trialdata[ind,]

trialdata$comparisontype <- factor(trialdata$comparisontype)
trialdata$intnode <- factor(trialdata$intnode)


frequencies = table(trialdata$intnode, trialdata$comparisontype)
varsByComp$data = as.data.frame(frequencies)$Freq

# Frequencies in Matrix for saving
allfrequencies = t(matrix(varsByComp$data ,nrow = 3))
write.table(cbind(comparisons,allfrequencies),file = "allfrequencies.csv", sep=',')
#  Average number of correct choices



meanCorrect = mean(blockdata$correct)
medianCorrect = median(subjectdata$avgcorrect)
sdCorrect = sd(subjectdata$avgcorrect)

# Average, sd, etc. of number of interventions
summary(subjectdata$avgtrialsperblock)
sd(subjectdata$avgtrialsperblock)
hist(subjectdata$avgtrialsperblock)

# What is  confidence based on ?
#  Certainty
blockdata$certainty = abs(.5 - blockdata$endprior)

plot(blockdata$certainty,blockdata$normconfidence)
abline(lm(blockdata$normconfidence~blockdata$certainty), col="red") # regression line (y~x) 

# Accuraacy
t.test(blockdata$normconfidence,blockdata$correct)

ConfidencebyAcc = tapply(blockdata$normconfidence, list(blockdata$correct),mean,na.rm=TRUE)
barplot(ConfidencebyAcc,col = c('cornflowerblue','chocolate'),ylab = 'z-score confidence rating',names.arg = c("Incorrect", "Correct"))



avgConfCorrect = tapply(blockdata[blockdata$correct==2,]$confidence, list(blockdata[blockdata$correct==2,]$subjectno),mean,na.rm=TRUE)

avgConfInCorrect = tapply(blockdata[blockdata$correct==1,]$confidence, list(blockdata[blockdata$correct==1,]$subjectno),mean,na.rm=TRUE)
indNoComp = names(avgConfInCorrect)

#  T test reported in paper
t.test(avgConfCorrect[indNoComp],avgConfInCorrect,paired = TRUE)


PredChoice = glm(blockdata$correct-1 ~ blockdata$normconfidence + as.factor(blockdata$subjectno) , family = "binomial")
summary(PredChoice)




#######################################################
############ Intervention Choices ############
#######################################################


#  Plot predictions and observed
par(mar = rep(2,4))
par(mfrow=c(4,5))
for(i in 1:length(comparisons)){
	comp =  comparisons[i]
	ind = varsByComp$Comparisontype == comp
	observed = rev(frequencies[,comp])
	observed = observed/numsubjects
	dataMod = varsByComp[ind,c('Node','IG')]
	dataMod = rev(tapply(dataMod$IG,list(dataMod$Node),sum))
	combined = do.call(rbind, list(dataMod,observed))
	# color = c('black','black','black','black')
	# title = comp
	title = comp
	xlabel = ''
	# datalabels = as.character(round(infogains,2))
	# datalabels = ""

	barplot(combined,horiz=TRUE,col=c('cornflowerblue','black'), main = title,xlab=xlabel,xlim = c(0,.9),las=1,beside = TRUE,cex.lab=1.5, cex.names=.1, cex.main=1.5,cex.axis = 1.3)
	# axis(2, at= c(1,2,3,4),labels= c("N 4","N 3","N 2","N 1"),tick = 0, las=1)
}




#########################################
############  Reaction Time ############
########################################



############  1. by comparison ############

ind = trialdata$trialno ==1
complikIG = tapply(trialdata$IGllh[ind],list(trialdata$comparisontype[ind]),sum)
complikLC = tapply(trialdata$LCllh[ind],list(trialdata$comparisontype[ind]),sum)
complikPT = tapply(trialdata$PTllh[ind],list(trialdata$comparisontype[ind]),sum)

varsByComp['IGDifPT'] = abs(varsByComp['IG'] -  varsByComp['propTotalMax'])
varsByComp['LCDifPT'] = abs(varsByComp['LC'] -  varsByComp['propTotalMax'])
varsByComp['IGDifLC'] = abs(varsByComp['IG'] -  varsByComp['LC'])
varsByComp['IGDifNewModel'] = abs(varsByComp['IG'] -  varsByComp['Pred_LC_PT'])

newModEnt = tapply(varsByComp$Pred_IG_PT,list(varsByComp$Comparisontype),shannonEnt)

rtbyType = tapply(trialdata$rt[ind],list(trialdata$comparisontype[ind]),median)
difIGPT = tapply(varsByComp$IGDifPT,list(varsByComp$Comparisontype),mean)
difLCPT = tapply(varsByComp$LCDifPT,list(varsByComp$Comparisontype),mean)
difIGLC = tapply(varsByComp$IGDifLC,list(varsByComp$Comparisontype),mean)
difIGNewModel = tapply(varsByComp$IGDifNewModel,list(varsByComp$Comparisontype),mean)

tapply(varsByComp$IG,list(varsByComp$Comparisontype),mean)

rankDifIGLC = vector()
for (c in 1:length(comparisons)){
	ind = varsByComp$Comparisontype == comparisons[c]
	rankDifIGLC[c] = sum(rank(varsByComp[ind,]$IG,ties.method = "max")!=rank(varsByComp[ind,]$LC,ties.method = "max"))#Kendall(varsByComp[ind,]$IG,varsByComp[ind,]$LC)$S
}

rankDifPTLC = vector()
for (c in 1:length(comparisons)){
	ind = varsByComp$Comparisontype == comparisons[c]
	rankDifPTLC[c] =  sum(rank(varsByComp[ind,]$propTotalMax,ties.method = "max")!=rank(varsByComp[ind,]$LC,ties.method = "max"))
}


rankDifIGPT = vector()
for (c in 1:length(comparisons)){
	ind = varsByComp$Comparisontype == comparisons[c]
	# rankDifIGPT[c] =  sum(rank(varsByComp[ind,]$IG,ties.method = "max")!=rank(varsByComp[ind,]$propTotalMax,ties.method = "max"))
	 rankDifIGPT[c] =  sum(cor(varsByComp[ind,]$IG,varsByComp[ind,]$propTotalMax,method="kendall"))
}


# Get residuals after accouning for total number of links
#  Note impact of IG fit is almost entirely explained via complexity number of links
residuals = residuals(lm(rtbyType ~  numlinks + newModEnt))

fit = lm(rtbyType ~  numlinks + newModEnt + rankDifIGPT)
summary(fit)
# Uncertainty about node choice

# Exploratory
fit1 = lm(residuals~ difIGPT + difLCPT + difIGLC+ difIGNewModel )
step <- stepAIC(fit1, direction="both")
summary(step)


#  Note impact of IG fit to a large degree explained via complexity /number of links
newfit = lm(rtbyType ~ numlinks + complikIG)
summary(newfit)


# Fit in paper and scatters
testfit = lm(rtbyType~ numlinks +  difIGPT + NodeUncertainty$Uncertainty )
summary(testfit)

# Alternative using rank difference (USED IN PAPER)
testfit = lm(rtbyType~ numlinks +  rankDifIGPT )
summary(testfit)

scatterCor(rankDifIGPT,rtbyType,c("IG-Centrality Mismatch","Median RT"),c(as.character(1:27)))
rcorr(rtbyType,difIGPT, type="pearson")

#  Plot and correlation used in paper 
p = qplot(rankDifIGPT,rtbyType, xlab = "Rank Correlation: IG and PT", ylab = "Median RT",geom=c("point","smooth"), method="lm", formula=y~x)
p + theme_bw()
rcorr(rtbyType,rankDifIGPT, type="pearson")



# write down if desired
compStats = data.frame(rtbyType,complikIG,complikPT,difIGPT,difIGLC,difLCPT, difIGNewModel,newModEnt,numlinks = numlinks$V1)
write.csv(compStats,"compstats.csv")



############  1. by trial ############
IGFitBySub = tapply(trialdata$IGllh[ind],list(trialdata$subjectno[ind]),sum)
PTFitBySub = tapply(trialdata$PTllh[ind],list(trialdata$subjectno[ind]),sum)

IGFit = rep(IGFitBySub,each=27)
PTFit = rep(PTFitBySub,each=27)

MoreComp = (IGFit - PTFit)

compsintrials = trialdata[ind,]$comparisontype
rtintrials = trialdata[ind,]$rt
rtintrials[rtintrials>8000] = NA

Modeldiftrial = c()
numlinksbytrial =c()
peakiness = c()
for (i in 1:length(compsintrials)){
	index = comparisons == compsintrials[i]
	Modeldiftrial[i] = difIGPT[index]
	numlinksbytrial[i] = numlinks[index]
	peakiness[i] = -NodeUncertainty$Uncertainty[index]
}

modelRatiobySubj = abs(fitdif)
modelRatio = rep(modelRatiobySubj,each=27)


######## THIS # Interaction of modelfit per trial and mixing of models in subjects is not significant
testfit = lm(rtintrials ~ numlinksbytrial  + as.factor(subjectNo) + Modeldiftrial  + Modeldiftrial:MoreComp + numlinksbytrial:peakiness)
summary(testfit)



############  1. by subject ############
guessingparam =  colMeans(samples$temp) 
nonmissing = guessingparam<=1

rtBysubj = tapply(trialdata$rt[ind],list(trialdata$subjectno[ind]),median)
plot( colMeans(samples$mixIG)[nonmissing], colMeans(samples$mixPT)[nonmissing])



# Difference in likelihood of model per person
fitdif = IGFitBySub- PTFitBySub
paramdif = (colMeans(samplesNoMix$mixIG) )/ (colMeans(samplesNoMix$mixIG) + colMeans(samplesNoMix$mixPT)  )
paramdiftest = colMeans(samplestest$mixIG)


paramdifHist = ggplot(data.frame(paramdif), aes(x=paramdif) ) + geom_histogram( colour="black", fill="white",binwidth = .05)
paramdifHist + theme_bw() + xlim(0,1) + xlab ("IG Tendency") + ylab ("Frequency") 


# 1. Correlation with accuracy: Positive! IG users more accurate
avgAcc = tapply(blockdata$correct, list(blockdata$subjectno),mean)
avgConf = tapply(blockdata$confidence, list(blockdata$subjectno),mean)

IGFitACC = lm(avgAcc ~ fitdif)
summary(IGFitACC)


# Scatter plot in paper
rcorr(avgAcc,fitdif, type="pearson")
rcorr(avgAcc,paramdif, type="pearson")

scatterCor(fitdif,avgAcc,c("IG fit - Centrality Fit","Average Accuracy"))
p = qplot(paramdif,avgAcc, xlab = "IG Tendency", ylab = "Accuracy",geom=c("point","smooth"), method="lm", formula=y~x)
p + theme_bw()

# 2. And number of trials: negative (IG users are quicker)
IGFitNoTrials = lm(subjectdata$avgtrialsperblock ~ fitdif)
summary(IGFitNoTrials)
rcorr(subjectdata$avgtrialsperblock ,fitdif, type="pearson")
rcorr(subjectdata$avgtrialsperblock,paramdif, type="pearson")

# Scatter plot in paper
scatterCor(fitdif,subjectdata$avgtrialsperblock,c("IG fit - Centrality Fit","Average number of trials"))

p = qplot(paramdif,subjectdata$avgtrialsperblock, xlab = "IG fit - PT Fit", ylab = "No. Interventions",geom=c("point","smooth"), method="lm", formula=y~x)
p + theme_bw()


# This might be partly due to non-comparative participants continuing to make interventions even when they observed an unanimous outcome
notmissing  = subjectdata$IGStopping<6
IGFitProceeded = lm(subjectdata[notmissing,]$IGStopping ~ fitdif[notmissing] )
summary(IGFitProceeded)




# 3. And reaction time: Positive! IG users take longer
rtbysubjfit = lm(rtBysubj ~ paramdif  )
summary(rtbysubjfit)

rcorr(rtBysubj,fitdif, type="pearson")
rcorr(rtBysubj,paramdif, type="pearson")

# Scatter plot in paper
scatterCor(fitdif,rtBysubj,c("IG fit - Centrality Fit","Median RT"))

p = qplot(paramdif,rtBysubj, xlab = "IG fit - PT Fit", ylab = "Median RT",geom=c("point","smooth"), method="lm", formula=y~x)
p + theme_bw()





########################################
######### Differences by Demographics ########
########################################

# get variables
Demographics = read.csv('Demographics.csv')
age = Demographics$age
gender = as.numeric(Demographics$gender)-1


Metacognition = c()
for (i in 1:105){
	index = blockdata$subjectno  == subjectdata$subjectno[i]
	Metacognition[i] = cor(blockdata[index,]$confidence, blockdata[index,]$correct)
}


#  Age: significant impact on rt, and marginal on confidence, but not on accuracy or paramdif
filter = age>8 & !is.na(age)
cor(age[filter],paramdif[filter])
regfit = glm( rtBysubj[filter]~  age[filter])
summary(regfit)



#  Gender: men were more confident, otherwise no difference in rts fitdiff, accuracy
# Coding: 1 is male, 0 female
filter = gender != 2
regfit = glm(avgConf[filter] ~ gender[filter])
summary(regfit)




########################################
######### IG Fit: Correlarion ########
########################################
correlations = c()
for(i in 1:length(comparisons)){
	comp = comparisons[i]
	ind = varsByComp$Comparisontype == comp
	observed = frequencies[,comp]
	observed = observed/105
	dataIG = varsByComp[ind,c('Node','IG')]
	correlations[i] = cor(dataIG$IG,observed)
}
names(correlations) = comparisons
barplot(sort(correlations), las =2)


difFromObserved = c()
for(i in 1:length(comparisons)){
	comp = comparisons[i]
	ind = varsByComp$Comparisontype == comp
	observed = frequencies[,comp]
	observed = observed/105
	dataIG = varsByComp[ind,c('Node','IG')]
	difFromObserved[i] = sum(abs(dataIG$IG-observed))
}
par(mar = rep(10,4))rankDifIGPT
names(difFromObserved) = comparisons
barplot(rev(sort(difFromObserved)), las =2, ylab = 'Absolute difference from Observed (on raw frequencies)')



barplot(t(cbind(difFromObserved,difIGPT)), las =2, beside=TRUE,ylab = 'Absolute difference from Observed (on raw frequencies)')

cor(difFromObserved,difIGPT)
scatterCor(complikIG,difIGPT,c("",""),datalabels = comparisons )


########################################
# IGFIT: Expected multinomial likelihood #
########################################

# Temperature parameter from stan model
#
temp = 0.3714406
NSim = 100000
lik = matrix(rep(0,NSim*27),ncol=27)
for (c in 1:length(comparisons)){
	ind = varsByComp$Comparisontype == comparisons[c]
	IGvals = varsByComp[ind,]$IG
	ChoiceProbs = exp(IGvals/temp)/sum(exp(IGvals/temp))
	# ChoiceProbs = IGvals/sum(IGvals)
	thissample = rmultinom(NSim,105,prob = ChoiceProbs)
	for (s in 1:dim(thissample)[2]){
		lik[s,c] = dmultinom(sample[,s], size = NULL, ChoiceProbs, log = FALSE)
	}
}

hist(lik[,1],breaks=50)
avglik = colMeans(lik)

# Get cutoff value of multinomial likelihood (e.g. Bottom 5%)
cutoff = c()
for (c in 1:length(comparisons)){
	cutoff[c] = quantile(lik[,c],c(.01))	
}

# Get multinomial lik of the actual data
dataLik = c()
allProbs = matrix(rep(0,3*27),ncol=3)

for (c in 1:dim(frequencies)[2]){
	ind = varsByComp$Comparisontype == comparisons[c]
	IGvals = varsByComp[ind,]$IG
	ChoiceProbs = exp(IGvals/temp)/sum(exp(IGvals/temp))
	allProbs[c,] = ChoiceProbs
	dataLik[c]  = dmultinom(frequencies[,c], size = NULL, ChoiceProbs, log = FALSE)
}

# Compare!!
dataLik>cutoff
cbind(comparisons,dataLik>cutoff)

########################################
####### IGFIT: Rank correlation ########
########################################
temp = 0.3714406


#  Look at rank correlations of real and expected frequencies

rankCors = c()
for (c in 1:length(comparisons)){
	ind = varsByComp$Comparisontype == comparisons[c]
	IGvals = varsByComp[ind,]$IG
	ChoiceProbs = exp(IGvals/temp)/sum(exp(IGvals/temp))
	simExp = rmultinom(1000,105,prob = frequencies[,c])

	cors = c()
	for (s in 1:dim(simExp)[2]){
		cors[s] = newRankCor(simExp[,s],IGvals)
	}
	rankCors[c] = mean(cors,na.rm=TRUE)
}


#  Get rank difference of model predictions
rankDifIGPT = vector()
for (c in 1:length(comparisons)){
	ind = varsByComp$Comparisontype == comparisons[c]
	rankDifIGPT[c] =  newRankCor(varsByComp[ind,]$IG,varsByComp[ind,]$propTotalMax)
	if(is.na(rankDifIGPT[c])){
		rankDifIGPT[c] =  newRankCor(varsByComp[ind,]$propTotalMax,varsByComp[ind,]$IG)
	}
}


nonMissing = !(is.na(rankDifIGPT))
scatterCor(rankCors[nonMissing],jitter(rankDifIGPT[nonMissing]),c("Rank Correlation: Data and IG","Rank Correlation: IG and relative Centrality"),datalabels = 1:27 )

plot(complikIG[nonMissing],jitter(rankDifIGPT[nonMissing]))

i = !(is.na(rankDifIGPT))
rcorr( rankDifIGPT[i],rankCors[i], type = "pearson")



# Correlations with data
IGFitted = numeric(0)
ProblemCors = numeric(0)
for (c in 1:length(comparisons)){
    ind = varsByComp$Comparisontype == comparisons[c]
    IG = varsByComp[ind,]$IG
    vals = softmax(IG,IG, 0.3717992)
   IGFitted = append(IGFitted,vals)
   print(cbind(comparisons[c],vals,varsByComp[ind,]$data))
   ProblemCors = append(ProblemCors,cor(IG,varsByComp[ind,]$data))
}

rcorr(IGFitted, varsByComp$dat)

rcorr( varsByComp$IG, varsByComp$data)

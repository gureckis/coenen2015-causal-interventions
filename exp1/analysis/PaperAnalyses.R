setwd("/Users/annacoenen/Dropbox/NYU/ActiveCausalLearning - GIT/exp 3/Data")

setwd("/Users/anna/Desktop/Dropbox/NYU/ActiveCausalLearning - GIT/exp 3/Data")

setwd("/Users/gureckisadmin/Dropbox/NYU/ActiveCausalLearning - GIT/exp 3/Data")

trialdata = read.csv("trialdata5.csv")
blockdata = read.csv("blockdata5.csv")
subjectdata = read.csv("subjectsdata5.csv")
varsByComp = read.csv("varsByComp.csv")
varsByComp = varsByComp[order(varsByComp$Comparisontype ), ]
NodeUncertainty = read.csv("NodeUncertainty.csv")
numlinks  = NodeUncertainty$numlinks
mixture = read.csv("mixture.csv")$mixture
temp = read.csv("temp.csv")$temp


library(ggplot2)
library(reshape2)
library(plotrix)
library("rjson")
library(calibrate)
library(MASS)
library(scatterplot3d)
library(Hmisc)
library(plyr)
library(entropy)

softmax = function( val, vals,temp ) {
	return ((exp(val/temp))/sum(exp(vals/temp)))
}

allnodes =c("N1","N2","N3")

blockdata$correct = as.numeric(blockdata$correct) 
subjectdata$avgcorrect = tapply(blockdata$correct,list(blockdata$subjectno),mean)
blockdata$time = cut(blockdata$blockno, breaks=c(2,11,20,29), labels=c('early','middle','late'))
blockdata$numtrials = c(tapply(trialdata$trialno, list(trialdata$blockno,trialdata$subjectno),max))


# When it was rational to do so, did they finish testing?
subjectdata$PropProceededRat = 0
subjectdata$NumUnanimous = 0

for (i in 0:max(trialdata$subjectno)){
	thisInd = (trialdata$subjectno == i) & (trialdata$trialno == 1) & (trialdata$newprior==1)
	thisIndNum = which(thisInd == TRUE)
	nextIndNum = thisIndNum +1
	numUnanimous = sum(thisInd)
	numProceeded = sum( trialdata[thisInd,]$blockno < trialdata[nextIndNum,]$blockno)
	if(numUnanimous>0){
		subjectdata[subjectdata$subjectno ==i,]$PropProceededRat = numProceeded/numUnanimous
	}
}


# When they weren't sure, did they proceed
subjectdata$PropProceededIrrat = 0
for (i in 0:max(trialdata$subjectno)){
	thisInd = (trialdata$subjectno == i) & (trialdata$trialno == 1) & (trialdata$newprior==.5)
	thisIndNum = which(thisInd == TRUE)
	nextIndNum = thisIndNum +1
	numUncertain = sum(thisInd)
	numProceeded = sum( trialdata[thisInd,]$blockno < trialdata[nextIndNum,]$blockno)
	if(numUncertain>0){
		subjectdata[subjectdata$subjectno ==i,]$PropProceededIrrat = numProceeded/numUncertain
	}
}


# Did they choose according to posterior?
blockdata$PropProceededIrrat = 0
for (i in 0:max(trialdata$subjectno)){
	thisInd = (trialdata$subjectno == i) & (trialdata$trialno == 1) & (trialdata$newprior==.5)
	thisIndNum = which(thisInd == TRUE)
	nextIndNum = thisIndNum +1
	numUncertain = sum(thisInd)
	numProceeded = sum( trialdata[thisInd,]$blockno < trialdata[nextIndNum,]$blockno)
	if(numUncertain>0){
		subjectdata[subjectdata$subjectno ==i,]$PropProceededIrrat = numProceeded/numUncertain
	}
}

subjectdata$StopIfConfirmed= 0
for (i in 0:max(trialdata$subjectno)){
	thisInd = (trialdata$subjectno == i) & (trialdata$trialno == 1)

	thisIndNum = which(thisInd == TRUE)
	nextIndNum = thisIndNum +1
	numUncertain = sum(thisInd)
	numProceeded = sum( trialdata[thisInd,]$blockno < trialdata[nextIndNum,]$blockno)
	if(numUncertain>0){
		subjectdata[subjectdata$subjectno ==i,]$PropProceededIrrat = numProceeded/numUncertain
	}
}

subjectdata$IGStopping = subjectdata$PropProceededRat/subjectdata$PropProceededIrrat



avgConfidence = tapply(blockdata$confidence,list(blockdata$subjectno),mean)
sdConfidence = tapply(blockdata$confidence,list(blockdata$subjectno),sd)
sdConfidence[sdConfidence==0] = NA

#  Get z-score confidence
for (i in 1:nrow(blockdata)){
	isubj = blockdata[i,]$subjectno
	blockdata[i,]$normconfidence = (blockdata[i,]$confidence - avgConfidence[toString(isubj)])/sdConfidence[toString(isubj)]
}

blockdata$certainty = abs(.5 - blockdata$endprior)


comparisons = c('CC vs. CC1',
 'CC vs. CE',
 'CC vs. Chain',
 'CC vs. ChainMidR',
 'CC vs. ChaintoEnd',
 'CC vs. OneLink12',
 'CC vs. OneLink13',
 'CC vs. OneLink21',
 'CC1 vs. CE',
 'CE vs. CE1',
 'CE vs. Chain',
 'CE vs. ChainMidR',
 'CE vs. ChaintoEnd',
 'CE vs. OneLink12',
 'CE vs. OneLink13',
 'CE vs. OneLink21',
 'Chain vs. ChainMidL',
 'Chain vs. ChainMidR',
 'Chain vs. ChainRev',
 'Chain vs. ChainRevEnd',
 'Chain vs. ChaintoEnd',
 'Chain vs. OneLink12',
 'Chain vs. OneLink13',
 'Chain vs. OneLink21',
 'Chain vs. OneLink23',
 'Chain vs. OneLink31',
 'Chain vs. OneLink32')





#######################################################
############ Useful Functions ############
#######################################################
#  Takes list of tables, data, whatever and puts it into csv file
writeThis = function(alldata,filename){
	for (d in 1:length(alldata)){
		name = paste(filename,'.txt',sep='')
		if (d==1) appendYN = FALSE
		else appendYN = TRUE
		write.table(alldata[d], file = name ,append = appendYN)
	}
}

#  Scatterplot with correlation in bottom right corner of the plot

scatterCor  = function( X, Y, names,datalabels = c()){
	xlimits = c(min(X)- (abs(max(X)-min(X))*.1),max(X)+ (abs(max(X)-min(X))*.1))
	cortext = paste("r = ",as.character(round(cor(X,Y),2)))
	plot(X,Y, xlab = names[1], ylab = names[2],xlim =xlimits)
	dims = par("usr")
	offset = abs(dims[2] - dims[1]) * 0.2
	textxy(dims[2]-offset,min(Y), labs=cortext, cx = 1.2, dcol = "black")
	textxy(X, Y, labs=datalabels, cx = 0.8, dcol = "black", m = c(0, 0))
	abline(lm(Y~X), col="red") 
}


shannonEnt = function(probs){
	return(-sum(probs* log(probs,2)))
}

shannonEntHalf = function(prob){
	probs = c(prob,1-prob)
	return(-sum(probs* log(probs,2)))
}


#  Rank correlation function that handles complete ties in second vector
newRankCor = function(vec1,vec2){
	if (sd(vec2)==0){
		simExp = rmultinom(1000,105,prob = c(1/3,1/3,1/3))
		cors = rep(NA, dim(simExp)[2])
		for (s in 1:dim(simExp)[2]){
			cors[s] = cor(simExp[,s],vec1,method="kendall",use="pairwise")
	}
	cor = mean(cors,na.rm=TRUE)

	}
	else {
		cor = cor(vec1,vec2,method="kendall",use="pairwise")
	}
return(cor)
}

#######################################################
############ Descriptives ############
#######################################################

ind = trialdata$trialno == 1

frequencies = table(trialdata[ind,]$intnode, trialdata[ind,]$comparisontype)
varsByComp$data = as.data.frame(frequencies)$Freq


#  Average number of correct choices
meanCorrect = mean(blockdata$correct)
medianCorrect = median(subjectdata$avgcorrect)
sdCorrect = sd(subjectdata$avgcorrect)

# Average, sd, etc. of number of interventions
summary(subjectdata$avgtrialsperblock)
sd(subjectdata$avgtrialsperblock)
hist(trialdata$avgtrialsperblock)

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
############ Learning over time ############
#######################################################

# Accuracy
# Descriptiuves
accuracyCondByPosition = tapply(blockdata$correct-1,list(blockdata$cond,blockdata$time),mean)
tapply(blockdata$correct,list(blockdata$time),mean)
barplot(accuracyCondByPosition,beside = TRUE,ylab = 'Accuracy per group',xlab = 'Time of presentation',col = c('cornflowerblue','chocolate','chartreuse3'),names.arg = c("Early (t1-t9)", "Mid (t10-t18)", "Late (t19-t27)"))

# Plot Accuracy over time
mm <- ddply(blockdata, "time", summarise, mmpg = mean(correct-1))
gplot = ggplot(mm, aes(x = factor(time), y = mmpg)) + geom_bar(stat = "identity")
gplot + scale_x_discrete(name="Time") + scale_y_continuous(name="% Correct") + theme_bw()

#  See model in other file for Bayesian repeated Measures logistic regression
# Logistic regression to look at impact on accuracy


# Stepwise
# Model without time
Fit1 <- glm(correct ~  as.factor(cond) + as.factor(subjectno), data = blockdata, family = "binomial")
# Model with time
Fit2 <- glm(correct ~  as.factor(cond)+ as.factor(time) + as.factor(subjectno), data = blockdata, family = "binomial")
summary(Fit2)
# Likelihood ratio test of difference between the two models
library(epicalc)
lrtest(Fit1,Fit2)




# Number of trials
# Descriptiuves
filter = blockdata$numtrials < 10

numtrialsCondByPosition = tapply(blockdata[filter,]$numtrials,list(blockdata[filter,]$cond,blockdata[filter,]$time),mean)

barplot(accuracyCondByPosition,beside = TRUE,ylab = 'Accuracy per group',xlab = 'Time of presentation',col = c('cornflowerblue','chocolate','chartreuse3'),names.arg = c("Early (t1-t9)", "Mid (t10-t18)", "Late (t19-t27)"))


# Plot Histogram

filter = blockdata$numtrials <=10

filtereddata  =blockdata[filter,]
trialHist = qplot(numtrials, data=filtereddata, geom="histogram",binwidth = 1)

trialHist + xlim(1, 5) + theme_bw()
scale_x_discrete(name="No. of Interventions") + scale_y_continuous(name="Frequency")


#  See model in other file for Bayesian repeated Measures logistic regression
# Logistic regression to look at impact on accuracy


# Stepwise
# Model without time
Fit1 <- glm(correct ~  as.factor(cond) + as.factor(subjectno), data = blockdata, family = "binomial")
# Model with time
Fit2 <- glm(correct ~  as.factor(cond)+ as.factor(time) + as.factor(subjectno), data = blockdata, family = "binomial")
summary(Fit2)
# Likelihood ratio test of difference between the two models
library(epicalc)
lrtest(Fit1,Fit2)


#  IG fit
blockdata$IGfit = trialdata[ind,]$IGllh
blockdata$PTfit = trialdata[ind,]$PTllh

IGLbyTime = tapply(blockdata$IGfit,list(blockdata$cond,blockdata$time),mean)

IGLbyTime = data.frame(test,row.names = c("early","middle","late"))

# Anova to look at impact on IG fit
fit <- aov(IGfit ~ time + as.factor(cond) + as.factor(subjectno), data=blockdata)

# Anova to look at impact on PT fit

fit2 <- aov(PTfit ~ time + as.factor(cond) + as.factor(subjectno), data=blockdata)


# 
barplot(IGLbyTime,beside = TRUE,ylab = 'IG: Average likelihood per trial',xlab = 'Time of presentation',col = c('cornflowerblue','chocolate','chartreuse3'),names.arg = c("Early (t1-t9)", "Mid (t10-t18)", "Late (t19-t27)"))



#######################################################
############ Intervention Choices ############
#######################################################
comptypes = sort(unique(modelpreds$comparisons))


# Sort by IG fit, best to worst
IGfitOrder = rev(order(rankCors))


par(mar = rep(2, 4))
par(mfrow=c(3,9))

for (t in 1:1){
	for(i in 1:length(comparisons)){
		comp = comparisons[IGfitOrder][i]
		if (t>1){
			ind = (trialdata$comparisontype == comp & trialdata$trialno == t )
		}
		else{
			ind = (trialdata$comparisontype == comp & trialdata$trialno == t )
		}
		optimalnode = trialdata[ind,]$optimalintnode[1]
		optimalnodeind = which(allnodes == optimalnode)
		# colors[optimalnodeind] = "black"
		infogains = 1+c(trialdata[ind,]$N1.339999[1],trialdata[ind,]$N2.339999[1],trialdata[ind,]$N3.339999[1],trialdata[ind,]$N4.339999[1])
		color =color.scale(infogains,.6,seq(0,1,by=0.1),.2)
		color = c('black','black','black','black')
		title = paste('Trial',t,comparisons[i+1])
		title = comp
		title = paste('Problem ',i)
		title = IGfitOrder[i]
		xlabel = c('Intervention Node')
		xlabel = "Choices"
		datalabels = as.character(round(infogains,2))
		datalabels = ""
		intnodes = trialdata[ind,]$intnode
		intnodes <- factor(intnodes,levels = c("N1","N2","N3"))
		# test <- hist( as.numeric(intnodes),horiz=TRUE, breaks= 0+0:3, labels= datalabels,
		# 	xaxt='n',col=color, main = title,ylim=c(0, length(intnodes)),xlab=xlabel)
		data <- table(intnodes)
		barplot(rev(data),horiz=TRUE,col=color, main = title,xlab=xlabel,las=1,xlim = c(0,105),cex.names=.1)
		# axis(2, at= c(1,2,3,4),labels= c("N 4","N 3","N 2","N 1"),tick = 0, las=1)
	}
}



ddply(varsByComp, .(Comparisontype), summarise, "corr" = cor(data, IGOnly, method = "pearson"))

#  Plot differences from observed
par(mar = rep(2,4))
par(mfrow=c(3,9))
for(i in 1:length(comparisons)){
	comp = comparisons[IGfitOrder][i]
	# comp = comparisons[i]
	ind = varsByComp$Comparisontype == comp
	observed = rev(frequencies[,comp])
	observed = observed/105
	dataIG = varsByComp[ind,c('Node','IG')]
	dataIG = rev(tapply(dataIG$IG,list(dataIG$Node),sum)) - observed
	dataMod = varsByComp[ind,c('Node','Pred_IG_PT')]
	dataMod = rev(tapply(dataMod$Pred_IG_PT,list(dataMod$Node),sum)) - observed
	combined = do.call(rbind, list(dataMod,dataIG))
	# color = c('black','black','black','black')
	title = comp
	title = paste('Problem ',IGfitOrder[i])
	title = IGfitOrder[i]
	xlabel = "Difference from data"
	xlabel = ''
	# datalabels = as.character(round(infogains,2))
	# datalabels = ""

	barplot(combined,horiz=TRUE,col=c('cornflowerblue','chocolate'), main = title,xlab=xlabel,xlim = c(-.3,.3),las=1,beside = TRUE,cex.lab=1.5, cex.names=.1, cex.main=1.5,cex.axis = 1.3)
	# axis(2, at= c(1,2,3,4),labels= c("N 4","N 3","N 2","N 1"),tick = 0, las=1)
}





#  Plot predictions and observed
par(mar = rep(2,4))
par(mfrow=c(3,9))
for(i in 1:length(comparisons)){
	comp = comparisons[IGfitOrder][i]
	ind = varsByComp$Comparisontype == comp
	observed = rev(frequencies[,comp])
	observed = observed/105
	dataMod = varsByComp[ind,c('Node','propTotalMax')]
	dataMod = rev(tapply(dataMod$propTotalMax,list(dataMod$Node),sum))
	combined = do.call(rbind, list(dataMod,observed))
	# color = c('black','black','black','black')
	# title = comp
	title = paste('Problem ',IGfitOrder[i])
	title = IGfitOrder[i]
	xlabel = ''
	# datalabels = as.character(round(infogains,2))
	# datalabels = ""

	barplot(combined,horiz=TRUE,col=c('cornflowerblue','black'), main = title,xlab=xlabel,xlim = c(0,.9),las=1,beside = TRUE,cex.lab=1.5, cex.names=.1, cex.main=1.5,cex.axis = 1.3)
	# axis(2, at= c(1,2,3,4),labels= c("N 4","N 3","N 2","N 1"),tick = 0, las=1)
}



#  Plot predictions and observed (grouped by Model!!)
par(mar = rep(2,4))
par(mfrow=c(3,9))
for(i in 1:length(comparisons)){
	comp = comparisons[IGfitOrder][i]
	ind = varsByComp$Comparisontype == comp
	observed = rev(frequencies[,comp])
	observed = observed/105
	dataMod = varsByComp[ind,c('Node','propTotalMax')]
	dataMod = rev(tapply(dataMod$propTotalMax,list(dataMod$Node),sum))
	combined = do.call(rbind, list(dataMod,observed))
	# color = c('black','black','black','black')
	# title = comp
	title = paste('Problem ',IGfitOrder[i])
	title = IGfitOrder[i]
	xlabel = ''
	# datalabels = as.character(round(infogains,2))
	# datalabels = ""

	barplot(combined,horiz=TRUE,col=c('cornflowerblue','black'), main = title,xlab=xlabel,xlim = c(0,.9),las=1,beside = TRUE,cex.lab=1.5, cex.names=.1, cex.main=1.5,cex.axis = 1.3)
	# axis(2, at= c(1,2,3,4),labels= c("N 4","N 3","N 2","N 1"),tick = 0, las=1)
}


dims = par("usr")
	offset = abs(dims[2] - dims[1]) * 0.2
	textxy(dims[2]-offset,0, labs='testfit')
	textxy(X, Y, labs=datalabels, cx = 0.8, dcol = "black", m = c(0, 0))

#  Plot predictions
par(mar = rep(2,4))
par(mfrow=c(3,9))
for(i in 1:length(comparisons)){
	comp = comparisons[IGfitOrder][i]
	ind = varsByComp$Comparisontype == comp
	dataMod = varsByComp[ind,c('Node','LC')]
	dataMod = rev(tapply(dataMod$LC,list(dataMod$Node),sum))
	# color = c('black','black','black','black')
	title = comp
	title = paste('Problem ',i)
	title = IGfitOrder[i]
	xlabel = "Difference from data"
	xlabel = ''
	# datalabels = as.character(round(infogains,2))
	# datalabels = ""

	barplot(dataMod,horiz=TRUE,col=c('black'), main = title,xlab=xlabel,xlim = c(-.3,.3),las=1,beside = TRUE,cex.lab=1.5, cex.names=.1, cex.main=1.5,cex.axis = 
	# axis(2, at= c(1,2,3,4),labels= c("N 4","N 3","N 2","N 1"),tick = 0, las=1)
}




#  Plot predictions (vertical)
par(mar = rep(2,4))
par(mfrow=c(3,9))
for(i in 1:length(comparisons)){
	comp = comparisons[IGfitOrder][i]
	ind = varsByComp$Comparisontype == comp
	dataMod = varsByComp[ind,c('Node','IG')]
	dataMod = tapply(dataMod$IG,list(dataMod$Node),sum)
	# color = c('black','black','black','black')
	title = comp
	title = paste('Problem ',i)
	title = IGfitOrder[i]
	title = ''
	xlabel = ''
	# datalabels = as.character(round(infogains,2))
	# datalabels = ""

	barplot(dataMod,col=c('black'), main = title,ylab=xlabel,ylim = c(0,1.1),las=1,beside = TRUE,cex.lab=.1, cex.names=.05, cex.main=1.1,cex.axis = 1.3,axes = FALSE)
	axis(1, at= c(1,2,3),labels= c("N1","N2","N3"),cex.axis=.9,tick = 0, las=1)
	axis(2, at= c(0,.5,1),tick = 1, las=1)

	# if (!is.na[i])){
	# 	cortext = paste("r =", round(ProblemCors[i],2))
	# }
	# else{
	# 	cortext = "N/A"
	# }
	
	# text(2,1.05,cortext)
}




#########################################
############  Reaction Time ############
########################################

########################################
# Likelihoods per problem #
########################################
# Temperature parameter from stan model
#
temp = .22
theta = .40
proplemLiksCombined =c()
for (c in 1:length(comparisons)){
	ind = varsByComp$Comparisontype == comparisons[c]
	IGvals = varsByComp[ind,]$IG
	PTSvals = varsByComp[ind,]$propTotalMax
	CombinedVals = theta*IGvals+(1-theta)*PTSvals
	ChoiceProbs = exp(CombinedVals/temp)/sum(exp(CombinedVals/temp))
	# ChoiceProbs = IGvals/sum(IGvals)
	proplemLiksCombined[c] = dmultinom(varsByComp[ind,]$data, size = NULL, ChoiceProbs, log = TRUE)
}

temp = .37
theta = 1
complikIG =c()
for (c in 1:length(comparisons)){
	ind = varsByComp$Comparisontype == comparisons[c]
	IGvals = varsByComp[ind,]$IG
	PTSvals = varsByComp[ind,]$propTotalMax
	CombinedVals = theta*IGvals+(1-theta)*PTSvals
	ChoiceProbs = exp(CombinedVals/temp)/sum(exp(CombinedVals/temp))

	# ChoiceProbs = IGvals/sum(IGvals)
	complikIG[c] = dmultinom(varsByComp[ind,]$data, size = NULL, ChoiceProbs, log = TRUE)
	print(comparisons[c])
	print(ChoiceProbs)
	print(complikIG[c])
}



temp = .30
theta = 0
complikPT =c()
for (c in 1:length(comparisons)){
	ind = varsByComp$Comparisontype == comparisons[c]
	IGvals = varsByComp[ind,]$IG
	PTSvals = varsByComp[ind,]$propTotalMax
	CombinedVals = theta*IGvals+(1-theta)*PTSvals
	ChoiceProbs = exp(CombinedVals/temp)/sum(exp(CombinedVals/temp))

	# ChoiceProbs = IGvals/sum(IGvals)
	complikPT[c] = dmultinom(varsByComp[ind,]$data, size = NULL, ChoiceProbs, log = TRUE)
}


############  1. by comparison ############

ind = trialdata$trialno ==1
complikIG = tapply(trialdata$IGllh[ind],list(trialdata$comparisontype[ind]),sum)
complikLC = tapply(trialdata$LCllh[ind],list(trialdata$comparisontype[ind]),sum)
complikPT = tapply(trialdata$PTllh[ind],list(trialdata$comparisontype[ind]),sum)

varsByComp['IGDifPT'] = abs(varsByComp['IG'] -  varsByComp['propTotalMax'])
varsByComp['LCDifPT'] = abs(varsByComp['LC'] -  varsByComp['propTotalMax'])
varsByComp['IGDifLC'] = abs(varsByComp['IG'] -  varsByComp['LC'])
varsByComp['IGDifNewModel'] = abs(varsByComp['IG'] -  varsByComp['Pred_LC_PT'])



weightIG = 0.40453003
weightPTS = 1-weightIG
tau = 0.21941733
test = varsByComp$IG * weightIG + varsByComp$propTotalMax * weightPTS

newModEnt = vector()
for (c in 1:length(comparisons)){
	comp_i = varsByComp$Comparisontype == comparisons[c]
	newModEnt[c] = shannonEnt( softmax(test[comp_i],test[comp_i],tau) )
}



rtbyType = tapply(trialdata$rt[ind],list(trialdata$comparisontype[ind]),median)

difIGPT = tapply(varsByComp$IGDifPT,list(varsByComp$Comparisontype),mean)
difLCPT = tapply(varsByComp$LCDifPT,list(varsByComp$Comparisontype),mean)
difIGLC = tapply(varsByComp$IGDifLC,list(varsByComp$Comparisontype),mean)
difIGNewModel = tapply(varsByComp$IGDifNewModel,list(varsByComp$Comparisontype),mean)

tapply(varsByComp$IG,list(varsByComp$Comparisontype),mean)

# rankDifIGLC = vector()
# for (c in 1:length(comparisons)){
# 	ind = varsByComp$Comparisontype == comparisons[c]
# 	rankDifIGLC[c] = sum(rank(varsByComp[ind,]$IG,ties.method = "max")!=rank(varsByComp[ind,]$LC,ties.method = "max"))#Kendall(varsByComp[ind,]$IG,varsByComp[ind,]$LC)$S
# }

# rankDifPTLC = vector()
# for (c in 1:length(comparisons)){
# 	ind = varsByComp$Comparisontype == comparisons[c]
# 	rankDifPTLC[c] =  sum(rank(varsByComp[ind,]$propTotalMax,ties.method = "max")!=rank(varsByComp[ind,]$LC,ties.method = "max"))
# }





# Get residuals after accouning for total number of links
#  Note impact of IG fit is almost entirely explained via complexity number of links
residuals = residuals(lm(rtbyType ~  numlinks + newModEnt))
fit = lm(residuals ~ rankDifIGPT)
summary(fit)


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
rcorr(rtbyType,rankDifIGPT, type="pearson")

#  Plot and correlation used in paper 
rcorr(rtbyType,rankDifIGPT, type="pearson")

p = ggplot(data.frame(rankDifIGPT, rtbyType), aes(x=rankDifIGPT, y=rtbyType)) +
    geom_point(shape=1) +    # Use hollow circles
    geom_smooth(method=lm, se=FALSE) 
p + xlab("Rank Correlation: IG and PTS")+ ylab("Median RT (ms)")+ theme_bw() + theme(panel.grid.major = element_blank(), panel.grid.minor = element_blank())

ggplot(data = data.frame(rankDifIGPT, rtbyType), aes(x = rankDifIGPT, y = rtbyType)) + geom_jitter( position = position_jitter(width = .03))  + scale_x_continuous(limits = c(-1.1, 1.1)) + geom_smooth(method="lm", fill=NA,color="black") + theme_classic()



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





#########################################
########  Individual Differences ########
#########################################
subjectdata$mixture = mixture
subjectdata$temp = temp
temp[temp>500] = 2



rtBysubj = tapply(trialdata$rt[ind],list(trialdata$subjectno[ind]),median)
plot( colMeans(samples$mixIG)[nonmissing], colMeans(samples$mixPT)[nonmissing])


paramdifHist = ggplot(data.frame(mixture), aes(x=mixture) ) + geom_histogram( colour="black", fill="white",binwidth = .05)
paramdifHist + theme_bw() + xlim(0,1.1) + xlab ("Theta") + ylab ("Frequency") 


# 1. Correlation with accuracy: Positive! IG users more accurate
avgAcc = tapply(blockdata$correct, list(blockdata$subjectno),mean)
avgConf = tapply(blockdata$confidence, list(blockdata$subjectno),mean)


residuals = residuals(lm(avgAcc~temp))
fit = lm(avgAcc~mixture+temp)
# Same for confidence, if desiredmi
# fit = lm(avgConf~mixture+temp)
summary(fit)
# Scatter plot in paper
# rcorr(avgAcc,fitdif, type="pearson")
rcorr(avgAcc,mixture, type="pearson")
rcorr(mixture,residuals, type="pearson")


p = ggplot(data.frame(mixture, residuals), aes(x=mixture, y=residuals)) +
    geom_point(shape=21,position = "jitter",fill="gray") +    # Use hollow circles
    geom_smooth(method=lm, se=FALSE) 
p + xlab("theta")+ ylab("Residual Accuracy")+ theme_bw() + theme(panel.grid.major = element_blank(), panel.grid.minor = element_blank())



# 2. And number of trials: negative (IG users are quicker)
IGFitNoTrials = lm(subjectdata$avgtrialsperblock ~ mixture)
summary(IGFitNoTrials)
rcorr(subjectdata$avgtrialsperblock ,fitdif, type="pearson")
rcorr(subjectdata$avgtrialsperblock,mixture, type="pearson")

p = ggplot(data.frame(mixture, subjectdata$avgtrialsperblock), aes(x=mixture, y=subjectdata$avgtrialsperblock)) +
    geom_point(shape=1,position = "jitter") +    # Use hollow circles
    geom_smooth(method=lm, se=FALSE) 
p + xlab("theta")+ ylab("No. trials")+ theme_bw() + theme(panel.grid.major = element_blank(), panel.grid.minor = element_blank())


# This might be partly due to non-comparative participants continuing to make interventions even when they observed an unanimous outcome
IGFitProceeded = lm(subjectdata$IGStopping ~ mixture )
summary(IGFitProceeded)


# 3. And reaction time: Positive! IG users take longer
rtbysubjfit = lm(rtBysubj ~ mixture  )
summary(rtbysubjfit)

rcorr(rtBysubj,mixture, type="pearson")

# Scatter plot in paper
p = ggplot(data.frame(mixture, rtBysubj), aes(x=mixture, y=rtBysubj)) +
    geom_point(shape=1,position = "jitter") +    # Use hollow circles
    geom_smooth(method=lm, se=FALSE) 
p + xlab("theta")+ ylab("Median RT")+ theme_bw() + theme(panel.grid.major = element_blank(), panel.grid.minor = element_blank())



# 4. And Uncertainty


blockdata$Uncertainty = -(blockdata$endprior * log(blockdata$endprior) + (1 - blockdata$endprior) * log(1-blockdata$endprior))
blockdata$Uncertainty[is.nan(blockdata$Uncertainty)] = 0
subjectdata$Uncertainty = tapply(blockdata$Uncertainty, list(blockdata$subjectno),mean)


fit = lm(subjectdata$Uncertainty~temp+mixture)
summary(fit)

residuals = residuals(lm(subjectdata$Uncertainty~temp))
rcorr(subjectdata$mixture,subjectdata$Uncertainty)
rcorr(subjectdata$mixture,residuals)



p = ggplot(data.frame(mixture,residuals), aes(x=mixture, y=residuals)) +
    geom_point(shape=1,position = "jitter") +    # Use hollow circles
    geom_smooth(method=lm, se=FALSE) 
p + xlab("theta")+ ylab("Uncertainty (res.)")+ theme_bw() + theme(panel.grid.major = element_blank(), panel.grid.minor = element_blank())


# 5. And Rational stopping 
rcorr(subjectdata$mixture,subjectdata$PropProceededRat)

p = ggplot(subjectdata, aes(x=mixture, y=-PropProceededRat+1)) +
	geom_jitter() +
    geom_point(shape=1,position = "jitter") +    # Use hollow circles
    geom_smooth(method=lm, se=FALSE) 
p + xlab("theta")+ ylab("Continuation Errors")+ theme_bw() + theme(panel.grid.major = element_blank(), panel.grid.minor = element_blank())
p+geom_jitter()



subjectdata$errorfromlearned = tapply(blockdata$errorfromlearned, list(blockdata$subjectno),mean)


# 5. And Rational belief updating

firstchosen = blockdata$hypselected==blockdata$hyp1
firstcorrect = blockdata$endprior>.5
this_i = blockdata$endprior ==.5
correctchoice = firstchosen ==firstcorrect
correctchoice[this_i] = NA

blockdata$correctGivenPost = correctchoice

CorrectUpdating = tapply(blockdata$correctGivenPost,list(blockdata$subjectno),mean,na.rm=T)


rcorr(mixture,CorrectUpdating)
res = residuals(lm(CorrectUpdating~temp))
rcorr(mixture,res)


p = ggplot(data.frame(mixture,res), aes(x=mixture, y=res)) +
    geom_point(shape=1,position = "jitter") +    # Use hollow circles
    geom_smooth(method=lm, se=FALSE)
p + xlab("theta")+ ylab("Correct Updating")+ theme_bw() + theme(panel.grid.major = element_blank(), panel.grid.minor = element_blank())

########################################
######### Differences by Demographics ########
########################################

# get variables
Demographics = read.csv('Demographics.csv')
age = Demographics$age
gender = as.numeric(Demographics$gender)-1
degree = Demographics$degree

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
thistemp = 0.3714406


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


difIGPT = 


#  Get rank difference of model predictions
rankDifIGLC = vector()
for (c in 1:length(comparisons)){
	ind = varsByComp$Comparisontype == comparisons[c]
	rankDifIGLC[c] =  newRankCor(varsByComp[ind,]$IG,varsByComp[ind,]$LC)
	if(is.na(rankDifIGLC[c])){
		rankDifIGLC[c] =  newRankCor(varsByComp[ind,]$LC,varsByComp[ind,]$IG)
	}
}

rcorr( rankDifIGPT,complikIG, type = "pearson")


p = ggplot(data.frame(rankDifIGPT,complikIG), aes(x=rankDifIGPT, y=complikIG)) +
    geom_point(shape=1) +    # Use hollow circles
    geom_smooth(method=lm, se=FALSE) 
p + xlab("Rank Correlation: IG and PTS")+ ylab("Log Likelihood: IG")+ theme_bw() + theme(panel.grid.major = element_blank(), panel.grid.minor = element_blank())

ggplot(data = data.frame(rankDifIGPT,complikPT), aes(x = rankDifIGPT, y = complikPT)) + geom_jitter( position = position_jitter(width = .03))  + scale_x_continuous(limits = c(-1.1, 1.1)) + geom_smooth(method="lm", fill=NA,color="black") + theme_classic()
ggplot(data = data.frame(rankDifIGPT,complikIG), aes(x = rankDifIGPT, y = complikIG)) + geom_jitter( position = position_jitter(width = .03))  + scale_x_continuous(limits = c(-1.1, 1.1)) + geom_smooth(method="lm", fill=NA,color="black") + theme_classic()
ggplot(data = data.frame(rankDifIGPT,proplemLiksCombined), aes(x = rankDifIGPT, y = proplemLiksCombined)) + geom_jitter( position = position_jitter(width = .03))  + scale_x_continuous(limits = c(-1.1, 1.1)) + geom_smooth(method="lm", fill=NA,color="black") + theme_classic()

complikPT_DF = data.frame(rankDifIGPT,complikPT)
colnames(complikPT_DF) = c('rankDif','compLik')
complikPT_DF$model = 'PTS'
complikIG_DF = data.frame(rankDifIGPT,complikIG)
colnames(complikIG_DF) = c('rankDif','compLik')
complikIG_DF$model = 'IG'

bothDF = rbind(complikPT_DF,complikIG_DF)

ggplot(data = bothDF, aes(x = rankDif, y = compLik, colour=model)) + geom_jitter( position = position_jitter(width = .03))  + scale_x_continuous(limits = c(-1.1, 1.1)) + geom_smooth(method="lm", fill=NA,color="black",aes(linetype = model, group = model)) + theme_classic()

# bubble chart
ggplot(data = data.frame(complikIG,complikPT,rankDifIGPT), aes(x = complikIG, y = complikPT,size=rankDifIGPT)) + geom_jitter( position = position_jitter(width = .03))   + geom_smooth(method="lm", fill=NA,color="black")  + theme_classic()

ggplot(data = data.frame(complikIG,complikPT,rankDifIGPT), aes(x = complikIG, y = complikPT,z=rankDifIGPT)) + geom_jitter( position = position_jitter(width = .03))   + geom_smooth(method="lm", fill=NA,color="black")  + theme_classic()

# 

multinomllh = function(params,comparisons,varsByComp,model){
	if(model=="IG"){mixture=1}
	else if(model=="PTS"){mixture=0}
	else{
		mixture = params[1]
	}
	temp = params[2]
	pOutcome = 0
	for (c in 1:length(comparisons)){
		ind = varsByComp$Comparisontype == comparisons[c]
		observed = varsByComp[ind,]$data
		IG =  varsByComp[ind,]$IG
		PTS = varsByComp[ind,]$propTotalMax
		# PTS  = PTS/sum(PTS)
		vals = mixture*IG + (1-mixture)*PTS
		# print(c(c,temp))
		pPred = exp(vals/temp) / sum(exp(vals/temp))
		pOutcome = pOutcome + log((dmultinom(observed, prob = pPred)))
	}
return(-pOutcome)
}

multinomllh(c(0.4045203, 0.2195447),comparisons,varsByComp)

model = "PTS"
nParams = 1
fits = optim(par = c(.5,1),fn = multinomllh, gr = NULL,comparisons,varsByComp,model, method = 'L-BFGS-B',lower = c(0,0.1), upper = c(1,10))


BIC = -2*fits$value + nParams*log(sum(varsByComp$data))



params = c(fits$par[1], fits$par[2])

mixture = 0 #params[1]
temp = params[2]

sampleWeighted= matrix(0,27,3)
varsByComp$Pred = 0
for (c in 1:length(comparisons)){
	ind = varsByComp$Comparisontype == comparisons[c]
	IG = varsByComp[ind,]$IG
	PTS = varsByComp[ind,]$propTotalMax
	vals = mixture*IG + (1-mixture)*PTS
	# print(c(c,temp))
	pPred = softmax(vals,vals,temp)
	varsByComp[ind,]$Pred = pPred
}

ModelRSquare = cor(varsByComp$Pred,varsByComp$data)^2


sampleFlip= matrix(0,27,3)
for (s in 1:1000){
	for (c in 1:length(comparisons)){
		ind = varsByComp$Comparisontype == comparisons[c]
		observed = varsByComp[ind,]$data
		IG = varsByComp[ind,]$IG
		PTS = varsByComp[ind,]$propTotalCat
		weight = runif(1) >mixture
		vals = weight*IG + (1-weight)*PTS 
		pPred = (vals/temp) / sum((vals/temp))
		sampleFlip[c,] =  sampleFlip[c,] + rmultinom(1,1, prob = pPred)
	}
}

multinomForward(c(0.4045203, 0.2195447),comparisons,varsByComp)


h<-hist(mixture, breaks=10, col="red", xlab="Theta") 
xfit<-seq(min(mixture),max(mixture),length=40) 
yfit<-dbeta(xfit,mean=mean(x),sd=sd(x)) 
yfit <- yfit*diff(h$mids[1:2])*length(x) 
lines(xfit, yfit, col="blue", lwd=2)
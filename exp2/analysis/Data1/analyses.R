user = Sys.info()[["user"]]

setwd(paste("/Users/",user,"/Dropbox/NYU/ActiveCausalLearning - GIT/exp 4/Data1",sep=""))
setwd("/Users/gureckisadmin/Dropbox/NYU/ActiveCausalLearning - GIT/exp 4/Data1")

trialdata1 = read.csv(paste("/Users/",user,"/Dropbox/NYU/ActiveCausalLearning - GIT/exp 4/Data1/trials.csv",sep=""))
trialdata1$condition = 1
trialdata2 = read.csv(paste("/Users/",user,"/Dropbox/NYU/ActiveCausalLearning - GIT/exp 4/Data2/trials.csv",sep=""))
trialdata2$condition = 2
trialdata2$subjectno = trialdata2$subjectno +1+ max(trialdata1$subjectno)

trialdata = rbind(trialdata1,trialdata2)


blockdata1 = read.csv(paste("/Users/",user,"/Dropbox/NYU/ActiveCausalLearning - GIT/exp 4/Data1/blocks.csv",sep=""))
blockdata1$condition = 1
blockdata2 = read.csv(paste("/Users/",user,"/Dropbox/NYU/ActiveCausalLearning - GIT/exp 4/Data2/blocks.csv",sep=""))
blockdata2$condition = 2
blockdata2$subjectno = blockdata2$subjectno +1+ max(trialdata1$subjectno)


blockdata = rbind(blockdata1,blockdata2)

# blockdata = read.csv("blocks.csv")
subjectdata = read.csv("subjects.csv")
varsByComp = read.csv("varsByComp.csv")
varsByComp = varsByComp[order(varsByComp$Comparisontype ), ]
# NodeUncertainty = read.csv("NodeUncertainty.csv")
# numlinks  = NodeUncertainty$numlinks

numsubjects = max(trialdata$subjectno)+1

library(scales)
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


blockdataAll = blockdata
ind = trialdata$trialno == 1 & trialdata$blockno > 22
trialdata = trialdata[ind,]
indB =  blockdata$blockno > 22
blockdata = blockdata[indB,]

#######################################################
############ Descriptives ############
#######################################################

# Get accuracy across blocks
blockacc = tapply(blockdataAll$correct, list(blockdataAll$blockno), mean)
plot(blockacc)



trialdata$comparisontype <- factor(trialdata$comparisontype)
trialdata$intnode <- factor(trialdata$intnode)


frequencies = table(trialdata$intnode, trialdata$comparisontype)
varsByComp$data = as.data.frame(frequencies)$Freq

# Frequencies in Matrix for saving
allfrequencies = t(matrix(varsByComp$data ,nrow = 3))
write.table(cbind(comparisons,allfrequencies),file = "allfrequencies.csv", sep=',')


#  Average number of correct choices
meanCorrect = tapply(blockdata$correct,list(blockdata$condition,blockdata$subjectno),mean)
medianCorrect = median(subjectdata$avgcorrect)
sdCorrect = tapply(blockdata$correct,list(blockdata$condition),mean)
meanNumInterventions  = tapply(blockdata$numtrials,list(blockdata$condition,blockdata$subjectno),mean)

sdNumInterventions = sd(blockdata$numtrials)

t.test(meanCorrect[1,],meanCorrect[2,])
t.test(meanNumInterventions[1,],meanNumInterventions[2,])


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
	dataMod = varsByComp[ind,c('Node','propTotalMax')]
	dataMod = rev(tapply(dataMod$propTotalMax,list(dataMod$Node),sum))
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




####################################
#######  1.Ind. Differences ########
####################################

temp = read.csv("temp.csv")$temp
mixture = read.csv("mixture.csv")$mixture
mixture[mixture<0]=0
mixture[mixture>1]=1


temp[temp>400] = 2

# Hist this
paramdifHist = ggplot(data.frame(mixture), aes(x=mixture,y = (..count..)/sum(..count..)) ) + geom_histogram( colour="black", fill="white",binwidth = .05)
paramdifHist + theme_bw() + xlim(0,1.1) + xlab (expression(theta)) + ylab("Frequency") +  scale_y_continuous(labels = percent) 


# 1. Correlation with accuracy: Positive! IG users more accurate
avgAcc = tapply(blockdata$correct, list(blockdata$subjectno),mean)
avgConf = tapply(blockdata$confidence, list(blockdata$subjectno),mean)

res = residuals(lm(avgacc1~temp))

rcorr(mixture,res)


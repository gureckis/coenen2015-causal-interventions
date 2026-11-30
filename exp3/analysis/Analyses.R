user = Sys.info()["user"]
setwd(paste("/Users/",user,"/Dropbox/NYU/ActiveCausalLearning - GIT/exp5/Data",sep=""))
# setwd("/Users/gureckisadmin/Dropbox/NYU/ActiveCausalLearning - GIT/exp 3/Data")

trials1 = read.csv(paste("/Users/",user,"/Dropbox/NYU/ActiveCausalLearning - GIT/exp 3/Data/trialdata5.csv",sep=""))
mixture1 = read.csv(paste("/Users/",user,"/Dropbox/NYU/ActiveCausalLearning - GIT/exp 3/Data/mixture.csv",sep=""))
mixture1[mixture1<0] = 0
temp1 = read.csv(paste("/Users/",user,"/Dropbox/NYU/ActiveCausalLearning - GIT/exp 3/Data/temp.csv",sep=""))
temp1[temp1>3] = 3

trials1 = trials1[trials1$trialno==1,]
subjectdat1 = data.frame(mixture = mixture1$mixture,temp = temp1$temp)
subjectdat1$medRT = tapply(trials1$rt, list(trials1$subjectno),median)
subjectdat1$avgcorrect = tapply(trials1$correct, list(trials1$subjectno),mean)

library(ggplot2)
library(Hmisc)
library(plyr)

shannonEnt = function(probs){
	return(-sum(probs* log(probs,2)))
}


blocks = read.csv("blocks.csv")

trials = read.csv("trials.csv")
trials$delay = as.factor(trials$delay)
trials$newprior[trials$newprior==0] = 0.000000001
trials$newprior[trials$newprior==1] = .999999999
subjects = read.csv("subjects.csv")
subjects$condition = as.factor(subjects$condition)

mixtureMLE = read.csv("mixture.csv")
tempMLE = read.csv("temp.csv")

subjects$mixture = mixtureMLE$mixture
subjects$temp = tempMLE$temp

subjects$temp[subjects$temp>3] = 3
subjects$mixture[subjects$mixture>1] = 1
subjects$mixture[subjects$mixture<0] = 0


varsByComp = read.csv("varsByComp.csv")
tapply(trials$intnode,list(trials$comparisontype,trials$condition),sum)
ddply(trials, .(condition,comparisontype,intnode), summarize, corMixRT = len()) 
countDat = count(trials, c("delay", "comparisontype","intnode"))

ggplot(data = countDat, aes(x = intnode,y=freq)) + geom_bar(stat="identity") + facet_grid( delay ~ comparisontype)
+ geom_bar(colour = "black", fill = "white") + facet_wrap( ~ delay, nrow=1) 
]
 theme_classic()



ind = trials$rt < 20000
ind2 = trials1$rt < 20000 

###################################################
############## Plot RTs by condition ##############
###################################################
rt1= data.frame(rt = trials$rt,cond = trials[ind,]$delay)
rt2= data.frame(rt = trials1$rt,cond = 'Exp 1')

allrts <- rbind(rt1)

ggplot(allrts, aes(rt, fill = cond)) + geom_density(alpha = 0.4)
ggplot(allrts, aes(rt, fill = cond)) + geom_histogram(alpha = 0.8, position="dodge") + scale_x_continuous(limits=c(0,10000)) + theme_bw()

tapply(allrts$rt,list(allrts$cond),median)

rtBySubj = tapply(trials$rt,list(trials$subjectno),mean)
subjects$medRT =rtBySubj 
summary(aov(medRT ~ condition, data=subjects))

p <- ggplot(trials, aes(factor(delay), log(rt)))
p + geom_boxplot()+ theme_classic()
ggplot(subjects, aes(medRT, fill = condition)) + geom_histogram()


###################################################
####### Stuff that may vary with theta ########### 
###################################################

# ind = subjects$temp<2
ggplot(data = subjects, aes(x = mixture, y = temp)) + geom_jitter( position = position_jitter(width = .03)) + facet_wrap( ~ condition) + scale_y_continuous(limits = c(0, 3)) + scale_x_continuous(limits = c(-.2, 1.1)) + geom_smooth(method="lm", fill=NA,color="black") + theme_classic()


ggplot(data = subjectdat1, aes(x = mixture, y = temp)) + geom_jitter( position = position_jitter(width = .03)) + scale_y_continuous(limits = c(0, 3)) + scale_x_continuous(limits = c(-.04, 1.04)) + geom_smooth(method="lm", fill=NA,color="black") + theme_classic()


ddply(subjects, .(condition), summarize, corMixTemp = rcorr(mixture, temp)) 



ggplot(data = subjects[ind,], aes(x = mixture, y = medRT)) + geom_jitter(position = position_jitter(width = .05)) + facet_wrap( ~ condition) + scale_y_continuous(limits = c(0, 10000)) + scale_x_continuous(limits = c(-.2, 1.1)) +  geom_smooth(method="lm", fill=NA)+ theme_bw()

ddply(subjects, .(condition), summarize, corMixRT = rcorr(mixture, medRT)) 



ggplot(data = subjects[ind,], aes(x = mixture, y = avgcorrect)) + geom_jitter(position = position_jitter(width = .05)) + facet_wrap( ~ condition) +  scale_x_continuous(limits = c(-.2, 1.1)) +  geom_smooth(method="lm", fill=NA) + theme_bw()

ddply(subjects, .(condition), summarize, corMixRT = rcorr(mixture, avgcorrect)) 


subjects$uncertainty = ddply(trials, .(subjectno), summarise, uncertainty = mean(shannonEnt(c(newprior,1-newprior))))$uncertaintyf



# ggplot(data=subjects, aes(x = mixture, y = temp)) + geom_jitter(height=.005,position = position_jitter(width = .05))


ggplot(data = subjectdat1, aes(x = mixture, y = temp)) + geom_jitter( position = position_jitter(width = .03)) + scale_y_continuous(limits = c(0, 10)) + scale_x_continuous(limits = c(-.2, 1.1)) + geom_smooth(method="lm", fill=NA,color="black") + theme_classic()
ggplot(data = subjectdat1, aes(x = mixture)) + geom_histogram(colour = "black", fill = "white",aes(y = (..count..)/sum(..count..)))  +scale_x_continuous(limits = c(0, 1.1)) + scale_y_continuous(name="Frequency", labels = percent)+ theme_classic()
ggplot(data = subjectdat1, aes(x = mixture, y = avgcorrect)) + geom_jitter( position = position_jitter(width = .03)) + geom_smooth(method="lm", fill=NA,color="black") + scale_y_continuous(name="Accuracy")+theme_classic()
ggplot(data = subjectdat1, aes(x = mixture, y = medRT)) + geom_jitter( position = position_jitter(width = .03)) + geom_smooth(method="lm", fill=NA,color="black") + scale_y_continuous(name="Median RT (ms)")+theme_classic()


###################################################
########### Just Histograms ###########
###################################################
ggplot(data = subjects, aes(x = temp)) + geom_histogram() + facet_wrap( ~ condition) + scale_x_continuous(limits = c(0, 5.5)) + theme_bw()


ggplot(data = subjects, aes(x = mixture)) + geom_histogram(colour = "black", fill = "white",aes(y = (..count..)/sum(..count..))) + facet_wrap( ~ condition, nrow=1) +scale_x_continuous(limits = c(0, 1.1)) + + theme_classic()


ggplot(data = subjects, aes(x = avgcorrect,fill=condition)) + geom_histogram(position='dodge') + facet_wrap( ~ condition)  

dodge <- position_dodge(width=0.9)



ggplot(subjects, aes(condition, avgconfidence)) + stat_summary(fun.y = "mean", fill = "grey50", geom = "bar") 
ggplot(subjects, aes(condition, uncertainty)) + stat_summary(fun.y = "mean", fill = "grey50", geom = "bar") 
ggplot(subjects, aes(condition, avgcorrect)) + geom_boxplot()
ggplot(subjects, aes(condition, uncertainty)) + geom_boxplot()

geom_bar(stat="identity",position="dodge") + geom_errorbar()
ggplot(subjects, aes(condition, temp)) + stat_summary(fun.y = "median", fill = "grey50", geom = "bar") 


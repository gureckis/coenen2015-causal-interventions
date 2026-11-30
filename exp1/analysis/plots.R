setwd("/Users/annacoenen/Dropbox/NYU/ActiveCausalLearning - GIT/exp 3/Data")

trialdata = read.csv("trialdata5.csv")
blockdata = read.csv("blockdata5.csv")
subjectdata = read.csv("subjectsdata5.csv")
#library(ggplot2)
library(reshape2)
library(plotrix)
library("rjson")
library(calibrate)
library(scatterplot3d)

# write.xls(mydata, "c:/mydata.xls")

#  Plot node selections (4 Nodes)
# comparisons = c('Diamond vs. DiamondBottomChain',
#  'LinktoCC vs. LinktoCCRev',
#  'LinktoChain vs. LinktoChain2',
#  'CC3 vs. Chain4',
#  'Chain4 vs. RevChain4',
#  'CC3 vs. CCChainMix',
#  'Chain4 vs. ChainEndNode',
#  'ChainEndNode vs. LinktoCE',
#  'LinktoCC vs. LinktoChain',
#  'CC vs. CE',
#  'CC vs. Chain',
#  'Chain vs. ChainRev',
#  'CE vs. Chain')

allnodes =c("N1","N2","N3")

# Comparison Data (3 Nodes)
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
CompsOrdered = unlist(labels(sort(complikIG,decreasing =TRUE)))

json_file <- "modelpreds.js"
json_data <- fromJSON(paste(readLines(json_file)))
labels  = rep(c("N1","N2","N3"),27)

modelpreds <- data.frame(matrix(unlist(json_data), ncol=4))
row.names(modelpreds) = labels
modelpreds$nodes = labels
modelpreds$comparisons = as.vector(sapply(comparisons, function (x) rep(x,3)))
comptypes = sort(unique(modelpreds$comparisons))

par(mar = rep(2, 4))
par(mfrow=c(3,9))

for (t in 1:1){
	for(i in 1:length(comparisons)){
		comp = comparisons[i]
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
		xlabel = c('Intervention Node')
		xlabel = "Choices"
		datalabels = as.character(round(infogains,2))
		datalabels = ""
		intnodes = trialdata[ind,]$intnode
		intnodes <- factor(intnodes,levels = c("N1","N2","N3"))
		# test <- hist( as.numeric(intnodes),horiz=TRUE, breaks= 0+0:3, labels= datalabels,
		# 	xaxt='n',col=color, main = title,ylim=c(0, length(intnodes)),xlab=xlabel)
		data <- table(intnodes)
		barplot(rev(data),horiz=TRUE,col=color, main = title,xlab=xlabel,las=1)
		# axis(2, at= c(1,2,3,4),labels= c("N 4","N 3","N 2","N 1"),tick = 0, las=1)
	}
}


meanbyblock <- tapply(as.numeric(trialdata$lh), list(trialdata$blockno), mean)
barplot(meanbyblock)

sum(trialdata$IGllh[trialdata$blockno <12 & trialdata$trialno == 1])
sum(trialdata$IGllh[trialdata$blockno >11 & trialdata$blockno <21 & trialdata$trialno == 1])
sum(trialdata$IGllh[trialdata$blockno >20 & trialdata$trialno == 1])

sum(trialdata$ECllh[trialdata$blockno <12 & trialdata$trialno == 1])
sum(trialdata$ECllh[trialdata$blockno >11 & trialdata$blockno <21 & trialdata$trialno == 1])
sum(trialdata$ECllh[trialdata$blockno >20 & trialdata$trialno == 1])





#######################################################
####### likelihoods/Accuracy by comparisontype #######
#######################################################
ind = trialdata$trialno ==1
complikIG = tapply(trialdata$IGllh[ind],list(trialdata$comparisontype[ind]),sum)
complikEC = tapply(trialdata$ECllh[ind],list(trialdata$comparisontype[ind]),sum)
complikLC = tapply(trialdata$LCllh[ind],list(trialdata$comparisontype[ind]),sum)



names = unlist(labels(complikIG))
X <- complikIG
nameX = 'complikIG'
Y <- complikLC
nameY = 'complikLC'

# Plot 2 at a time (IG versus EC)
names = unlist(labels(complikIG))

par(mar=c(4.5,4.5,1,1)) 
limits = range(X,Y) 
# limits = extendrange(limits,f = 0.1)
plot(X,Y,asp=1,
	ylim = c(limits), ylab = nameY,
	xlim = c(limits), xlab = nameX)
textxy(X, Y, labs=names, cx = 0.8, dcol = "black", m = c(0, 0))
lines( par()$usr[1:2], par()$usr[3:4] )

numSubjects = length(unique(trialdata$subjectno))
abline((log(.33333333) * numSubjects), 0,col = "gray60")
abline(h = 0, v = (log(.33333333) * numSubjects),col = "gray60")


#  3D Plots
scatterfun = scatterplot3d(complikIG,complikEC,complikLC,pch=16,highlight.3d=TRUE,type="h", xlim = c(-1.2,0),ylim = c(-1.2,0),zlim = c(-1.2,0))
scatterfun.coords <- scatterfun$xyz.convert(complikIG,complikEC,complikLC)
text(scatterfun.coords$x,scatterfun.coords$y, labels= names,cex=.7, pos=4)

# Show variability just for information gain
plot(complikIG)
textxy(X,names(X), labs=names, cx = 0.5, dcol = "black", m = c(0, 0))

# Save likelihood of each model for each comparisontype
writeThis(list(complikIG,complikEC,complikLC),'test')



#  Look at some current model
ind = trialdata$trialno ==1
complikModel = tapply(trialdata$modelLLH[ind],list(trialdata$comparisontype[ind]),sum)

plot(complikModel)
textxy(complikModel,names(complikModel), labs=names, cx = 0.5, dcol = "black", m = c(0, 0))


#######################################################
########## likelihoods/Accuracy by subject ############
#######################################################

ind = trialdata$trialno ==1
complikIG = tapply(trialdata$IGllh[ind],list(trialdata$subjectno[ind]),sum)
complikEC = tapply(trialdata$ECllh[ind],list(trialdata$subjectno[ind]),sum)
complikLC = tapply(trialdata$LCllh[ind],list(trialdata$subjectno[ind]),sum)

subjectdata$avgcorrect = tapply(trialdata$correct[ind],list(trialdata$subjectno[ind]),mean)

# Plot 2 at a time (IG versus EC)
names = unlist(labels(complikIG))
X <- complikIG
nameX = 'complikLC'
Y <- complikLC
nameY = 'complikLC'

# Plot 2 at a time (IG versus EC)
par(mar=c(4.5,4.5,1,1)) 
limits = c(min(X,Y),max(X,complikEC))
plot(X,Y,asp=1,
	ylim = limits, ylab = nameY,
	xlim = limits, xlab = nameX)
# textxy(X, Y, labs=names, cx = 0.8, dcol = "black", m = c(0, 0))
lines( par()$usr[1:2], par()$usr[3:4] )
numSubjects = length(unique(trialdata$subjectno))
abline((log(.33333333) * 27), 0,col = "gray60")
abline(h = 0, v = (log(.33333333) * 27),col = "gray60")

#  Scatterplot: Likelihood and Accuracy, inc. Correlations
subjectdata$IGllh = complikIG
subjectdata$ECllh = complikEC
subjectdata$LCllh = complikLC

scatterCor(subjectdata$IGllh,subjectdata$avgcorrect,c("IG likelihood","Average  Correct"))
scatterCor(subjectdata$ECllh,subjectdata$avgcorrect,c("EC likelihood","Average  Correct"))
scatterCor(subjectdata$LCllh,subjectdata$avgcorrect,c("LC likelihood","Average  Correct"))



#  Bargraph with summed likelihood and proportion of subjects best described by model
barplot(c(sum(complikIG>complikEC &complikIG>complikLC)/numSubjects,sum(complikEC>complikIG &complikEC>complikLC)/numSubjects ,sum(complikLC>complikIG &complikLC>complikEC)/numSubjects),names.arg = c("IG","EC","LC"),ylab = "% of participants best classified by model")
sum(complikECLC>complikIG &complikECLC>complikLC)



#  Bargraph with summed likelihood and proportion of subjects best described by model
barplot(c(sum(complikIG>complikEC &complikIG>complikLC)/numSubjects,sum(complikEC>complikIG &complikEC>complikLC)/numSubjects ,sum(complikLC>complikIG &complikLC>complikEC)/numSubjects),names.arg = c("IG","EC","LC"),ylab = "% of participants best classified by model")
sum(complikECLC>complikIG &complikECLC>complikLC)



tabdata = table(trialdata$IGllh,trialdata$IG)
aggregate.table( trialdata, g1, g2, mean )


#########################################
############  Reaction Time ############
########################################
ind = trialdata$trialno ==1
complikIG = tapply(trialdata$IGllh[ind],list(trialdata$comparisontype[ind]),sum)
complikLC = tapply(trialdata$LCllh[ind],list(trialdata$comparisontype[ind]),sum)
complikPT = tapply(trialdata$PTllh[ind],list(trialdata$comparisontype[ind]),sum)

DifPTLC = abs(complikLC-complikPT)

rtbyType = tapply(trialdata$rt[ind],list(trialdata$comparisontype[ind]),median)


scatterCor(DifPTLC,rtbyType,c('Representative vs Link Comparison','Median RT'),datalabels = names(rtbyType))
abline(lm(rtbyType~DifPTLC), col="red") # regression line (y~x) 




#######################################################
############  Grouped bar plot: Average likelihood by group and time (early, middle, late) ############\
#######################################################
test = matrix(numeric(0), 3,3) 
for (g in 0:2) {
	# early
	test[1,g+1]= sum(trialdata$IGllh[trialdata$blockno <12 & trialdata$trialno == 1  & trialdata$cond == g]) / length(trialdata$IGllh[trialdata$blockno <12 & trialdata$trialno == 1  & trialdata$cond == g]) 
	test[2,g+1]= sum(trialdata$IGllh[trialdata$blockno >11 & trialdata$blockno <21 & trialdata$trialno == 1  & trialdata$cond == g]) / length(trialdata$IGllh[trialdata$blockno >11 & trialdata$blockno <21 & trialdata$trialno == 1  & trialdata$cond == g])
	test[3,g+1]= sum(trialdata$IGllh[trialdata$blockno >20  & trialdata$trialno == 1  & trialdata$cond == g]) / length(trialdata$IGllh[trialdata$blockno >20  & trialdata$trialno == 1  & trialdata$cond == g])
}

barplot(test,beside = TRUE,ylab = 'IG: Average likelihood per trial'
	)





#######################################################
### Correlations of model predictions with choices ####
#######################################################
correlations = matrix(numeric(0), 3,4) 
for (g in 0:2) {
	# for (t in 0:2 ) {
		# timeInd = trialdata$blockno - 2 > t * 9 & trialdata$blockno <= (t+1)*9
		ind = trialdata$trialno == 1  & trialdata$cond == g
		thisdata  = trialdata[ind,]
		counts = c()
		for (c in comptypes) {
			ind2 = (thisdata$comparisontype == c)
			intnodes = thisdata[ind2,]$intnode
			counts = c(counts,table(factor(intnodes,levels = allnodes)))
		}

		ind3 = modelpreds$comparisons %in% comptypes
		predictions = modelpreds[ind3,]
		# i = 10-sum(is.na(correlations[,1]))
		correlations[g+1,1] = cor(counts,predictions[1])
		correlations[g+1,2] = cor(counts,predictions[2])
		correlations[g+1,3] = cor(counts,predictions[3]) 
		correlations[g+1,4] = cor(counts,predictions[4]) 
	# }
}

choices = as.data.frame(with(trialdata,table(comparisontype,intnode)))
choices.sort<-choices[order(choices$comparisontype),] 
choices.sort 

choicesRank = choices
for (c in 1:length(comptypes) ) {
	ind = choicesRank$comparisontype == comptypes[c]
	choicesRank$Freq[ind] = rank(choicesRank$Freq[ind])
}


order(modelpreds[modelpreds$comparisons =='CC vs. CE','X1'])

modelpredsRank = modelpreds
for (c in 1:length(comptypes)) {
	for (m in 1:4) {
		ind = modelpredsRank$comparisons == comptypes[c] 
		modelpredsRank[ind,m] = rank(modelpreds[ind,m])
	}
}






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
	cortext = paste("R = ",as.character(round(cor(X,Y),2)))
	plot(X,Y, xlab = names[1], ylab = names[2])
	dims = par("usr")
	offset = abs(dims[2] - dims[1]) * 0.2
	textxy(dims[2]-offset,min(Y), labs=cortext, cx = 1.2, dcol = "black")
	textxy(X, Y, labs=datalabels, cx = 0.8, dcol = "black", m = c(0, 0))
	abline(lm(Y~X), col="red") 
}



#######################################################
############ Other ############
#######################################################


#  Average sdsdfsdf
meanbycond <- tapply(subjectdata$avgcorrect, list(subjectdata$condition), mean)
stdevbycond <- tapply(subjectdata$avgcorrect, list(subjectdata$condition), sd)
stderrbycond <- stdevbycond / sqrt(length(stdevbycond))
chart <- barplot(meanbycond, col = "blue",names.arg=c("Change Chip","Reset","Continuous"),ylab = "Average correct",ylim=c(0,1))
error.bar(chart,meanbycond, stderrbycond)


# ANOVAs
anoresult  = aov(subjectdata$avgcertainty ~ subjectdata$cond, data=subjectdata)
summary(anoresult)
print(model.tables(anoresult,"means"),digits=3)

# Regression
trialdata$temporal = (trialdata$cond == 'temporal')*1
fit <- lm(trialdata$ ~ x1 + x2 + x3, data=mydata)


groupedBarMean <- function(data,groupfactor,categoryfactor,values,title,ylabel,filter) {
	if(exists("filter")) {
		data = data[filter,] }
	aggdata <-aggregate(data[[values]], by=list(g1 = data[[groupfactor]], g2 = data[[categoryfactor]]), FUN=mean, na.rm=TRUE)
	print(aggdata)
	plotdata <- dcast(aggdata, aggdata$g1 ~ aggdata$g2)
	barplot(as.matrix(plotdata[1:nrow(plotdata),2:ncol(plotdata)]), main = title, xlab=ylabel, 
		col=c("darkblue","red","green"),beside = TRUE)
		legend("topright",y=NULL,plotdata$aggdata,fill=c('blue','red','green'))
}



groupedBarMean(trialdata,"cond","trialno","infogainNAIVE","Infogain by trial","Trial Number",trialdata$trialno<3)
groupedBarMean(trialdata,"cond","trialno","expinfogainNAIVE","Expected Infogain by trial","Trial Number",trialdata$trialno<4)

#  HIST: intervention by closeness to selectors
filtereddata = trialdata[trialdata$correct == 1,]
	hist(trialdata$position, breaks= -1+0:3, col = "blue", main = "Intervention node by closeness to selectors", xlab = '',
		xaxt='n',labels = c('Closest','Middle','Last'))



# Some plots
error.bar <- function(x, y, upper, lower=upper, length=0.1,...){
	if(length(x) != length(y) | length(y) !=length(lower) | length(lower) != length(upper))
	stop("vectors must be same length")
	arrows(x,y+upper, x, y-lower, angle=90, code=3, length=length, ...)
}
hist(subjectdata$avgtrialsperblock,xlab = "Average number of interventions per block",col = "blue",main = "",ylab = "Participants")
hist(subjectdata$avgemissedinfogain,xlab = "Average difference from optimal infogain",ylab = "Participants",col = "blue",main = "",breaks = 20)
hist(subjectdata$proportionoptimal,xlab = "Proportion optimal",col = "blue",main = "",breaks = 20)
hist(subjectdata$avgcertainty,xlab = "Average certainty before stopping",ylab = "Participants",col = "blue",main = "",breaks = 20)
hist(subjectdata$avgcorrect,xlab = "Average Correct",ylab = "Participants",col = "blue",main = "",xlim = c(.5,1))



test = hist(subjectdata$avgcorrect*5,xlab = "Blocks correct",ylab = "Participants",col = "blue",main = "",breaks = 5)
str(test)

# What is  confidence based on ?
blockdata$certainty = abs(.5 - blockdata$endprior)
plot(blockdata$certainty,blockdata$confidence)
abline(lm(blockdata$confidence~blockdata$certainty), col="red") # regression line (y~x) 


#  Average number of trials per block by Conditioj
meanbycond <- tapply(subjectdata$avgtrialsperblock, list(subjectdata$condition), mean)
stdevbycond <- tapply(subjectdata$avgtrialsperblock, list(subjectdata$condition), sd)
stderrbycond <- stdevbycond / sqrt(length(stdevbycond))
chart <- barplot(meanbycond, col = "blue",names.arg=c("Change Chip","Reset","Continuous"),ylab = "Interventions per block",ylim=c(0,3))
error.bar(chart,meanbycond, stderrbycond)



#  Average correct of trials per block by Conditioj
meanbycond <- tapply(subjectdata$avgcorrect, list(subjectdata$condition), mean)
stdevbycond <- tapply(subjectdata$avgcorrect, list(subjectdata$condition), sd)
stderrbycond <- stdevbycond / sqrt(length(stdevbycond))
chart <- barplot(meanbycond, col = "blue",names.arg=c("Change Chip","Reset","Continuous"),ylab = "Average correct",ylim=c(0,1))
error.bar(chart,meanbycond, stderrbycond)


meanbycond <- tapply(subjectdata$avgcertainty, list(subjectdata$condition), mean)

meanbycond <- tapply(trialdata$certainty, list(trialdata$cond), mean)

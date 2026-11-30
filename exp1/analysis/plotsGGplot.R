library(ggplot2)
qplot()


# Old version

nonMissing = !(is.na(rankDifIGPT))
scatterCor(rankCors[nonMissing],jitter(rankDifIGPT[nonMissing]),c("Rank Correlation: Data and IG","Rank Correlation: IG and relative Centrality"),datalabels = 1:27 )

#  ggplot version

p =qplot( rankDifIGPT,rankCors, ylab = "Rank Correlation: IG and Data", xlab = "Rank Correlation: IG and RC")
p + theme_bw()





# Old version

scatterCor(rankDifIGPT,rtbyType,c("IG-Centrality Mismatch","Median RT"),c(as.character(1:27)))

#  ggplot version
p = qplot(rankDifIGPT,rtbyType, xlab = "Rank Correlation: IG and PTS", ylab = "Median RT",geom=c("point","smooth"), method="lm", formula=y~x)
p + theme_bw()



#  ggplot version
p = qplot(rankDifIGPT,rtbyType, xlab = "Rank Correlation: IG and PTS", ylab = "Median RT",geom=c("point","smooth"), method="lm", formula=y~x)
p + theme_bw()



# p =qplot( rankDifIGPT,complikIG, ylab = "Log Likelihood IG", xlab = "Rank Correlation: IG and PT",geom=c("point","smooth"), method="lm", formula=y~x)
# p + theme_bw()
# rcorr(rankDifIGPT,complikIG, type="pearson")



# p =qplot( rankDifIGPT,complikPT, ylab = "Log Likelihood PT", xlab = "Rank Correlation: IG and PT",geom=c("point","smooth"), method="lm", formula=y~x)
# p + theme_bw()
# rcorr(rankDifIGPT,complikPT, type="pearson")



#  Scatter tau and theta
temp[temp<0] = 0
dat = data.frame(mixture, temp)

p + theme_bw()


ggplot(dat, aes(x=mixture, y=log(temp))) +
    geom_point(shape=1) +    # Use hollow circles
    geom_smooth(method=lm,   # Add linear regression line
                se=FALSE) + theme_bw() #+ scale_y_continuous(limits = c(0, 2))

p = ggplot(dat, aes(x=mixture, y=log(temp))) +
    geom_point(shape=1,position = "jitter") +    # Use hollow circles
    geom_smooth(method=lm, se=FALSE) 
p + theme_bw() + theme(panel.grid.major = element_blank(), panel.grid.minor = element_blank())



######
library(reshape)
subsetDF = varsByComp[c("Node", "IG", "data","withPriors","Comparisontype")]
subsetDF$data = subsetDF$data/105
longDF = melt(subsetDF,id=c("Node","Comparisontype"),variable_name="model")
ggplot(longDF) + geom_bar(aes(x=Node, y=value,fill=model), stat="identity", position=position_dodge())+ scale_fill_grey() + facet_wrap(~Comparisontype) + theme_classic() 

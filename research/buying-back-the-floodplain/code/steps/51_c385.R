library(HonestDiD); library(parallel)
D <- "rev47/data/"
ld <- function(nm){ b <- read.csv(paste0(D,"es_",nm,"_beta.csv")); S <- as.matrix(read.csv(paste0(D,"es_",nm,"_sigma.csv"))); dimnames(S)<-NULL; list(hb=b$hb,b=b$b,S=S)}
specs <- expand.grid(nm=c("full","nocovid"), tg=c("avg","peak"), stringsAsFactors=FALSE)
lv <- function(E,tg){ h <- E$hb[E$hb>=0]; if (tg=="avg") as.numeric(h %in% 3:7)/5 else as.numeric(h==3) }
RMone <- function(E,l,M) { r <- createSensitivityResults_relativeMagnitudes(betahat=E$b, sigma=E$S, numPrePeriods=sum(E$hb<0), numPostPeriods=sum(E$hb>=0), Mbarvec=M, l_vec=l, gridPoints=3000, grid.lb=-25, grid.ub=25); c(r$lb[1], r$ub[1]) }
grid <- c(0,0.1,0.25,0.5,0.75,1,1.5,2)
jobs <- do.call(rbind, lapply(1:nrow(specs), function(i) data.frame(i=i, M=grid)))
out <- mclapply(1:nrow(jobs), function(j){ s<-specs[jobs$i[j],]; E<-ld(s$nm); ci<-RMone(E,lv(E,s$tg),jobs$M[j]); data.frame(nm=s$nm,tg=s$tg,M=jobs$M[j],lb=ci[1],ub=ci[2]) }, mc.cores=2)
RM <- do.call(rbind,out); write.csv(RM, paste0(D,"honestdid_RM_widegrid.csv"), row.names=FALSE); print(RM)
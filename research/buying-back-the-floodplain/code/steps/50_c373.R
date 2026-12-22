library(HonestDiD); library(parallel)
D <- "rev47/data/"
ld <- function(nm){ b <- read.csv(paste0(D,"es_",nm,"_beta.csv")); S <- as.matrix(read.csv(paste0(D,"es_",nm,"_sigma.csv"))); dimnames(S)<-NULL; list(hb=b$hb,b=b$b,S=S)}
specs <- expand.grid(nm=c("full","nocovid"), tg=c("avg","peak"), stringsAsFactors=FALSE)
lv <- function(E,tg){ h <- E$hb[E$hb>=0]; if (tg=="avg") as.numeric(h %in% 3:7)/5 else as.numeric(h==3) }
RMone <- function(E,l,M) { r <- createSensitivityResults_relativeMagnitudes(betahat=E$b, sigma=E$S, numPrePeriods=sum(E$hb<0), numPostPeriods=sum(E$hb>=0), Mbarvec=M, l_vec=l); c(r$lb[1], r$ub[1]) }
grid <- c(0,0.1,0.25,0.5,0.75,1,1.5,2)
jobs <- do.call(rbind, lapply(1:nrow(specs), function(i) data.frame(i=i, M=grid)))
out <- mclapply(1:nrow(jobs), function(j){ s<-specs[jobs$i[j],]; E<-ld(s$nm); ci<-RMone(E,lv(E,s$tg),jobs$M[j]); data.frame(nm=s$nm,tg=s$tg,M=jobs$M[j],lb=ci[1],ub=ci[2]) }, mc.cores=2)
RM <- do.call(rbind,out); write.csv(RM, paste0(D,"honestdid_RM_grid.csv"), row.names=FALSE); print(RM)
# breakdown by bisection (C-LF)
brk <- mclapply(1:nrow(specs), function(i){ s<-specs[i,]; E<-ld(s$nm); l<-lv(E,s$tg)
  g <- RM[RM$nm==s$nm & RM$tg==s$tg,]; ok <- g$lb>0; lo <- max(g$M[ok]); hi <- min(g$M[!ok & g$M>lo])
  for (it in 1:6){ m <- (lo+hi)/2; ci <- RMone(E,l,m); if (ci[1]>0) lo<-m else hi<-m }
  data.frame(nm=s$nm,tg=s$tg,brk_lo=lo,brk_hi=hi) }, mc.cores=2)
BRK <- do.call(rbind,brk); write.csv(BRK, paste0(D,"honestdid_RM_breakdown.csv"), row.names=FALSE); print(BRK)
# smoothness: FLCI and conditional
Mv <- c(0,0.01,0.02,0.05,0.1,0.2)
SD <- do.call(rbind, lapply(1:nrow(specs), function(i){ s<-specs[i,]; E<-ld(s$nm); l<-lv(E,s$tg)
  do.call(rbind, lapply(c("FLCI","Conditional"), function(me){ r <- createSensitivityResults(betahat=E$b, sigma=E$S, numPrePeriods=sum(E$hb<0), numPostPeriods=sum(E$hb>=0), Mvec=Mv, l_vec=l, method=me)
    data.frame(nm=s$nm,tg=s$tg,method=me,M=r$M,lb=r$lb,ub=r$ub)})) }))
write.csv(SD, paste0(D,"honestdid_SD.csv"), row.names=FALSE); print(SD)
OR <- do.call(rbind, lapply(1:nrow(specs), function(i){ s<-specs[i,]; E<-ld(s$nm); l<-lv(E,s$tg)
  o <- constructOriginalCS(betahat=E$b, sigma=E$S, numPrePeriods=sum(E$hb<0), numPostPeriods=sum(E$hb>=0), l_vec=l); data.frame(nm=s$nm,tg=s$tg,lb=o$lb,ub=o$ub)}))
write.csv(OR, paste0(D,"honestdid_original.csv"), row.names=FALSE); print(OR)
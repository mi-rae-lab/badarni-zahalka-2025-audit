# Independent matrix implementation of the entire Plate E grid in base R.
# Inputs are a separate reading of Table 2, ordered FN.CI, PT.CI, FN.NH, PT.NH.
x <- read.csv("plates/E_covariance.csv")
grid <- expand.grid(rho_CI = (-40:40)/40, rho_NH = (-40:40)/40)
stopifnot(nrow(x) == 81L^2, all(grid == x[names(grid)]))
w <- c(1,-1,-1,1)
estimate <- sum(w * c(6.40,9.509,10.55,11.366))
project <- function(r, s, n, b) {
    vapply(r, function(rho) {
        Sigma <- diag(s) %*% matrix(c(1,rho,rho,1),2) %*% diag(s)
        drop(crossprod(b, Sigma %*% b))/n
    }, numeric(1))
}
v1 <- project(grid$rho_CI, c(4.93,4.46), 25, w[1:2])
v2 <- project(grid$rho_NH, c(4.40,5.28), 28, w[3:4])
se <- sqrt(v1 + v2)
df <- 1 / ((v1/se^2)^2/24 + (v2/se^2)^2/27)
p <- 2 * pt(-abs(estimate)/se, df)
ref <- data.frame(gap_uV=estimate, SE_uV=se, Welch_df=df, Welch_p=p)
stopifnot(all(is.finite(as.matrix(x))), all(se>0), all(p>0), all(p<=1))
rel <- abs(x[names(ref)]/ref - 1)
stopifnot(all(rel < 1e-10), all((x$Welch_p < .05) == (p < .05)))
cat("Plate E. Base R covariance matrix check passed at all 6561 correlation pairs.\n")
cat("Gap, SE, fractional Welch df and two-sided p agree within 1e-10 relative error.\n")
cat("All decisions agree at .05. The grid is a sensitivity analysis with no probability weights.\n")

# Independent R checks of the second-round aggregate analyses.
# Run from the audit root with Rscript analysis/extend.R. Base R + stats/utils.
# The article and supplement values below are independent of the Python inputs.
dir.create("results", showWarnings = FALSE, recursive = TRUE)
checks <- list()
# Each row is CI mean, NH mean, CI sample SD, NH sample SD.
# Table 2, p. 4, Table 3, p. 7, and the Pz paragraph on p. 5.
fn <- c(6.40, 10.55, 4.93, 4.40)
fs <- c(2.61, 2.02, 1.59, 1.79)
ptarget <- c(9.509, 11.366, 4.46, 5.28)
ps <- c(2.594, 2.134, 1.49, 1.75)
fnlat <- c(501.80, 492.07, 67.27, 48.19)
ptlat <- c(554.72, 517.59, 65.04, 65.80)
pttext <- c(486.79, 502.72, 70.82, 65.58)
gap <- function(x, y) sum((x - y)[1:2] * c(1, -1))

# Within-site differences of separately measured peaks. The same children
# must contribute both margins within group. Give each mean and SD a full
# .01 of slack in either direction, also for the three-decimal Pz means.
site_bound <- function(x, y, n) {
  delta <- gap(x, y)
  upper <- sqrt(sum(((x + y)[3:4] + 2 * .01)^2 / n))
  lower <- max(0, abs(delta) - 4 * .01) / upper
  c(gap = delta, selimit = upper, tlow = lower,
    pupper = 2 * pt(-lower, min(n) - 1))
}
for (site in c("FCz", "Pz")) {
  fc <- site == "FCz"
  counts <- if (fc) rbind(cbind(22:25, 28:25), c(25, 28)) else
                    rbind(c(24, 28), c(25, 27), c(25, 28))
  for (i in seq_len(nrow(counts))) {
    n <- counts[i, ]
    key <- paste(site, n[1], n[2], sep = ".")
    checks[[key]] <- if (fc) site_bound(fn, fs, n) else site_bound(ptarget, ps, n)
  }
}

# Full nominal pairs. Form covariance matrices, project onto (1,-1), and
# combine the two groups using Welch's reference degrees of freedom.
diagonal <- function(x, y, rho) {
  n <- c(25, 28)
  w <- c(1, -1)
  v <- vapply(3:4, function(i) {
    s <- diag(c(x[i], y[i]))
    cov <- s %*% matrix(c(1, rho, rho, 1), 2) %*% s
    drop(crossprod(w, cov %*% w))
  }, numeric(1)) / n
  delta <- gap(x, y)
  se <- sqrt(sum(v))
  df <- 1 / sum((v / sum(v))^2 / (n - 1))
  c(gap = delta, se = se, df = df, p = 2 * pt(-abs(delta) / se, df))
}
for (rho in c(-1, 0, .8, 1)) {
  checks[[paste("amp", rho, sep = ".")]] <- diagonal(fn, ptarget, rho)
  checks[[paste("lat", rho, sep = ".")]] <- diagonal(fnlat, ptlat, rho)
  checks[[paste("prose", rho, sep = ".")]] <- diagonal(fnlat, pttext, rho)
}

# Supplement Table 4. All observed difference waves, allowing a full .01
# in each mean and SD. See ALL_OBSERVED.md for assumptions and the tail bound.
wave_f <- c(7.34, 14.75, 5.47, 5.56)
wave_p <- c(8.32, 10.32, 3.05, 4.53)
wave_bound <- function(nf, np, common) {
  bound <- vapply(1:2, function(i) {
    n <- c(nf[i], np[i])
    k <- common[i]
    stopifnot(k >= 2, k <= min(n))
    # Incidence weights on each child in the union yield a Gram matrix.
    W <- cbind(c(rep(1 / n[1], n[1]), rep(0, n[2] - k)),
               c(rep(0, n[1] - k), rep(-1 / n[2], n[2])))
    s <- c(wave_f[i + 2], -wave_p[i + 2]) + c(.01, -.01)
    u <- s * sqrt((n - 1) / (k - 1))
    sum((W %*% u)^2)
  }, numeric(1))
  upper <- sum(bound)
  lower <- (abs(gap(wave_f, wave_p)) - 4 * .01) / sqrt(upper)
  c(var = upper, t = lower, p = 2 * pt(-lower, min(common) - 1))
}
checks$obs.printed <- wave_bound(c(25, 27), c(25, 28), c(25, 27))
checks$obs.alt <- wave_bound(c(25, 27), c(24, 27), c(24, 26))
stopifnot(checks$obs.printed["p"] < .05, checks$obs.alt["p"] > .05)

# Check the counterreview's three hypothetical site models in R's linear
# model routines. Here NH comes first. Work in orthogonal coordinates:
# two scaled group means and the residual sums of squares and products.
# No coordinates represent study participants. Cholesky factors check that
# both proposed group covariances are positive definite. Fit the tested
# between-group term last for each Type III hypothesis.
check_model <- function(n, means, sd, off, expect) {
  residuals <- lapply(1:2, function(i) {
    S <- diag(sd[i, ]^2)
    S[upper.tri(S)] <- off
    S[lower.tri(S)] <- t(S)[lower.tri(S)]
    chol((n[i] - 1) * S)
  })
  Y <- rbind(sqrt(n) * means, residuals[[1]], residuals[[2]],
             matrix(0, sum(n) - 8, 3))
  g <- c(sqrt(n), rep(0, sum(n) - 2))
  d <- c(sqrt(n) * c(1, -1), rep(0, sum(n) - 2))
  fit <- lm(Y ~ 0 + g + d)
  main <- lm(Y ~ 0 + d + g)
  # Test stimulus contrasts orthogonal to the constant across three levels.
  effects <- function(object) {
    uv <- anova(object, X = ~1, test = "Spherical")
    mv <- anova(object, X = ~1, test = "Wilks")
    c(uv[2, "F"], mv[2, "approx F"], mv[2, "Wilks"])
  }
  between <- anova(lm(rowMeans(Y) ~ 0 + g + d))[2, "F value"]
  results <- c(between, effects(main), effects(fit))
  stopifnot(max(abs(results - expect)) < 5e-7)
  # Marginal contrasts, SEs and p values use the same residual df.
  pair <- vapply(summary(fit), function(z) z$coefficients["d", c(1, 2, 4)],
                 numeric(3))
  pair[1:2, ] <- 2 * pair[1:2, ]
  if (n[1] == 26) {
    stopifnot(all(round(pair[1, ], 3) == c(4.144, -.768, -.595)),
              all(round(pair[3, ], 3) == c(.003, .463, .221)))
  } else {
    stopifnot(all(round(pair[1, ], 3) == c(-.393, 1.857, -.459)),
              all(round(pair[2, ], 3) == c(1.359, 1.311, .453)),
              all(round(pair[3, ], 3) == c(.774, .163, .315)))
  }
}
check_model(c(26, 24),
  rbind(c(10.54500112, 2.79591241, 2.01964700),
        c(6.40063651, 3.56382427, 2.61499891)),
  rbind(c(4.40040991, 3.89041026, 1.78996833),
        c(4.93040993, 3.40041024, 1.58996841)),
  c(10.60186086, 3.37581413, 2.59323997),
  c(1.35612115, 77.4983502, 61.000712, .278104166,
    13.5536482, 11.2876637, .675526825))
for (alt in c(FALSE, TRUE)) {
  s <- rbind(c(5.28205837, 4.95475516, 1.75197518),
             c(4.44207278, 4.46024056, 1.48923618))
  if (alt) {
    old <- sum(c(26, 24) * s[, 2]^2)
    s[, 2] <- c(5.28, sqrt((old - 26 * 5.28^2) / 24))
  }
  check_model(c(27, 25),
    rbind(c(8.46849990, 11.36630341, 2.13423516),
          c(8.86133446, 9.50949990, 2.59350015)),
    s, c(4.18397500, 3.02458445, 2.75662690),
    c(.19021747, 71.9369479, 127.769537, .160898894,
      1.73613039, 1.7542235, .933183189))
}

# Four separately measured peaks. Parameterize the covariance in R as
# a Kronecker product, allowing both sources of correlation to change.
for (r in c(0, .5, .8)) for (theta in c(0, .5, .8)) {
  R2 <- function(x) matrix(c(1, x, x, 1), 2, 2)
  M <- kronecker(R2(theta), R2(r))
  chol(M)
  w <- c(1, -1, -1, 1)
  cells <- rbind(fn, fs, ptarget, ps)
  contrast <- sum(w * (cells[, 1] - cells[, 2]))
  variance <- diag(t(w * cells[, 3:4]) %*% M %*% (w * cells[, 3:4])) / c(25, 28)
  se <- sqrt(sum(variance))
  df <- se^4 / sum(variance^2 / c(24, 27))
  prob <- 2 * pt(-abs(contrast) / se, df)
  label <- paste("four", as.integer(10*r), as.integer(10*theta), sep = ".")
  checks[[label]] <- c(gap=contrast, se=se, df=df, p=prob)
}
values <- unlist(checks)
stopifnot(length(values) == 122, !anyDuplicated(names(values)), all(is.finite(values)))
out <- data.frame(key = names(values), value = sprintf("%.17g", values))
write.csv(out, "results/independent.csv", quote = FALSE, row.names = FALSE)
cat(length(values), "additional R checks and three alternative site models passed.\n")

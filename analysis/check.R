# Independent aggregate replay for Badarni-Zahalka et al. (2025).
# DOI 10.1038/s41598-025-24476-9. Base R and its stats/utils packages.
# Source values manually transcribed by Reader A. No individual records.
# Execute from the project root with Rscript analysis/check.R.
options(digits = 16)
dir.create("results", showWarnings = FALSE, recursive = TRUE)

# Each row is CI mean, CI SD, NH mean, NH SD, CI n, NH n.
# Assume nominal sample sizes unless the supplementary table says otherwise.
row_input <- function(cm, cs, hm, hs, cn = 25, hn = 28) {
  c(cm = cm, cs = cs, hm = hm, hs = hs, cn = cn, hn = hn)
}
data <- rbind(
  # Table 2, p. 4. FCz and Pz, novel / target / standard.
  FN.amp = row_input(6.40, 4.93, 10.55, 4.40),
  FT.amp = row_input(3.56, 3.40, 2.80, 3.89),
  FS.amp = row_input(2.61, 1.59, 2.02, 1.79),
  PN.amp = row_input(8.861, 4.44, 8.468, 5.28),
  PT.amp = row_input(9.509, 4.46, 11.366, 5.28),
  PS.amp = row_input(2.594, 1.49, 2.134, 1.75),
  # Table 3, p. 7. These parametric summaries complement the reported U tests.
  FN.lat = row_input(501.80, 67.27, 492.07, 48.19),
  FT.lat = row_input(502.72, 65.58, 486.79, 70.82),
  FS.lat = row_input(464.32, 79.58, 415.81, 63.68),
  PN.lat = row_input(532.16, 83.97, 547.11, 88.8),
  PT.lat = row_input(554.72, 65.04, 517.59, 65.80),
  PS.lat = row_input(422.72, 42.66, 404.50, 26.07),
  # Pz paragraph p. 5, independently retained for sensitivity.
  PTextN.lat = row_input(492.07, 48.19, 501.80, 67.27),
  PTextT.lat = row_input(486.79, 70.82, 502.72, 65.58),
  PTextS.lat = row_input(415.81, 63.68, 464.32, 79.58),
  # Table 1 p. 3 and demographics and behavior pp. 2-3.
  forward = row_input(9.08, 1.91, 11.75, 2.05),
  backward = row_input(9.32, 2.56, 10.18, 2.00),
  age = row_input(9.79, 1.81, 9.19, 1.80),
  IQ = row_input(119, 25.21, 125, 21.94),
  RT = row_input(.73, .11, .67, .12),
  # Preprocessing p. 11. Treat reported spreads as SD.
  ocular = row_input(2.12, .33, 2.16, .36),
  trials = row_input(94.43, 3.94, 93.55, 5.05),
  # Supplement, Early Components and Table 4. Also see main p. 4.
  early = row_input(2.54, 1.34, 1.96, .92),
  dwaveF = row_input(7.34, 5.47, 14.75, 5.56, hn = 27),
  dwaveP = row_input(8.32, 3.05, 10.32, 4.53)
)

# Signed CI minus NH and two independent-sample variance conventions.
two_group <- function(cm, cs, hm, hs, cn, hn) {
  n <- c(cn, hn)
  v <- c(cs^2, hs^2)
  pooled <- weighted.mean(v, n - 1)
  delta <- cm - hm
  t_stat <- delta / sqrt(pooled * sum(1/n))
  vmean <- v / n
  wdf <- sum(vmean)^2 / sum(vmean^2 / (n - 1))
  interval <- delta + sqrt(sum(vmean)) * qt(c(.025, .975, .05, .95), wdf)
  c(diff = delta, pooledT = t_stat,
    pooledP = 2 * pt(-abs(t_stat), sum(n - 1)),
    welchLo = interval[1], welchHi = interval[2],
    lo90 = interval[3], hi90 = interval[4], d = delta / sqrt(pooled))
}
replay <- setNames(lapply(rownames(data), function(key) {
  do.call(two_group, as.list(data[key, ]))
}), rownames(data))

# Two repeated levels allow tests on each person's sum and difference.
# Reconstruct the within-group pooled difference variance from the published
# interaction F, conditional on complete pairs, ordinary mixed ANOVA, and
# treating rounded means, SDs and interaction F as their printed values.
n <- c(25, 28)
k <- sum(1/n)
span <- data[c("forward", "backward"), ]
m <- span[, c("cm", "hm")]
sd <- span[, c("cs", "hs")]
m_dif <- m[1, ] - m[2, ]
m_sum <- colSums(m)
interaction_F <- 10.66
var_dif <- as.numeric(diff(m_dif)^2 / (interaction_F * k))
var_total <- weighted.mean(colSums(sd^2), n - 1)
cov_fb <- (var_total - var_dif) / 2
var_sum <- var_total + 2 * cov_fb
stopifnot(var_sum > 0, var_dif > 0)
digit <- c(
  group = as.numeric(diff(m_sum)^2 / (k * var_sum)),
  # Equal group weights (Type III) for the marginal task contrast.
  task = mean(m_dif)^2 / (k * var_dif / 4),
  interaction = interaction_F,
  sumVar = var_sum,
  diffVar = var_dif,
  cov = cov_fb
)

# Demographics p. 2. Pearson chi-square without Yates correction.
category <- function(ci, nh) {
  fit <- chisq.test(rbind(ci, nh), correct = FALSE)
  c(chi = unname(fit$statistic), p = fit$p.value)
}
replay$digit <- digit
replay$sex <- category(c(9, 16), c(10, 18))
replay$language <- category(c(7, 18), c(10, 18))
replay$ses <- category(c(14, 11), c(12, 16))

# Two-sided Pearson reference from p. 5 coefficients. Actual pairwise n
# and rank ties are unavailable. This is no exact Spearman reconstruction.
r <- c(r553 = .553, r368 = .368, r400 = .400, r512 = .512,
       r060 = .060, r043 = .043)
df <- c(25, 53, 53, 25, 53, 25) - 2
p <- 2 * pt(-abs(r) * sqrt(df / (1 - r^2)), df)
for (id in names(r)) replay[[id]] <- c(p = unname(p[id]))
# Illustrative BH families of four, padding unknown tests with p = 1.
for (family in list("r553", c("r368", "r400"))) {
  q <- p.adjust(c(p[family], rep(1, 4 - length(family))), method = "BH")
  for (id in family) replay[[id]]["bh"] <- q[[id]]
}

# Table 3 U reference, normal approximation without ties. Report both
# the uncorrected result and a 0.5 continuity adjustment towards the mean.
u <- c(FN.lat = 297, FT.lat = 305.50, FS.lat = 224.50,
       PN.lat = 318, PT.lat = 250, PS.lat = 245.50)
sigma <- sqrt(prod(n) * (sum(n) + 1) / 12)
for (id in names(u)) {
  gap <- abs(u[[id]] - prod(n) / 2)
  pu <- 2 * pnorm(-pmax(0, gap - c(0, .5)) / sigma)
  replay[[id]][c("u0", "u1")] <- pu
}

flat <- unlist(replay)
stopifnot(!anyDuplicated(names(flat)), all(is.finite(flat)),
          nrow(data) == 25, length(flat) == nrow(data) * 8 + 6 + 6 + 6 + 3 + 12)
tab <- data.frame(key = names(flat), value = sprintf("%.17g", flat))
write.csv(tab, file = "results/r.csv", quote = FALSE, row.names = FALSE)
check <- read.csv("results/r.csv", stringsAsFactors = FALSE)
stopifnot(identical(check$key, names(flat)),
          isTRUE(all.equal(check$value, unname(flat), tolerance = 1e-15)))
cat(nrow(check), "reference values written to results/r.csv\n")

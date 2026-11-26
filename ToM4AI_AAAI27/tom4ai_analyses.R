# Exploratory analyses for the ToM4AI (AAAI-27) extended abstract.
# These analyses are NOT in the HSSC manuscript. They use the same raw RMET file and
# the same scoring rules as Analysis_script/15_final_manuscript_figures.R, and they
# do not modify any file outside ToM4AI_AAAI27/.
#
# Run from the project root (the folder that contains Results/):
#   Rscript ToM4AI_AAAI27/tom4ai_analyses.R
# Options: --project-root PATH, --output-dir PATH (default ToM4AI_AAAI27/outputs)
# Needs base R only for the analyses; ggplot2 (and optionally ragg) for Figure A1.
#
# Analyses (all exploratory, not preregistered):
#   A1  Model-level stability across the five runs: run-level accuracy, how many models
#       fall on both sides of the adult mean, and agreement of model rankings (Kendall tau-b).
#   A2  Answer change by model: any change across the five requests (HSSC measure) and
#       two-request disagreement (share of answer pairs that differ), which does not
#       depend on the number of requests.
#   A3  Accuracy versus answer change across models: all 21, within Anthropic and OpenAI, and
#       within the six GPT-5 models (GPT-4o and GPT-4.1 excluded).
#   A4  OpenAI versus Anthropic answer change (permutation test of developer labels).
#   A5  Item level: item accuracy versus item answer-change rate. These two are partly linked
#       by construction (a cell with both correct and incorrect answers counts as changed), so
#       the main test relates item accuracy in one developer's models to answer change in the
#       other developer's models. Error stability is reported per cell (share of cells with any
#       wrong answer that gave the same wrong word in every request) and, for reference, per answer.
#   A6  Robustness of the item-retention result: by developer, by condition and
#       leaving out one model at a time.
# Outputs: outputs/tom4ai_analyses_results.txt, outputs/tom4ai_models.csv,
#          outputs/tom4ai_items.csv, outputs/FigA1_items.png/.pdf (two panels, cross-developer)

if (!isTRUE(l10n_info()[["UTF-8"]])) for (loc in c("C.UTF-8", "en_US.UTF-8", "en_AU.UTF-8"))
  if (nzchar(suppressWarnings(Sys.setlocale("LC_CTYPE", loc)))) break
B <- 20000L          # permutations per test
SEED <- 20261118L
MAX_API_FAIL <- 0.50
HUMAN_MEAN <- 26.2; N_ITEMS <- 36; HUMAN_PCT <- 100 * HUMAN_MEAN / N_ITEMS

# ---- Locate project and read data --------------------------------------------------------
args <- commandArgs(trailingOnly = TRUE)
arg_value <- function(flag, default = NULL) { i <- match(flag, args); if (is.na(i)) default else args[i + 1L] }
script_arg <- grep("^--file=", commandArgs(), value = TRUE)
script_file <- if (length(script_arg)) sub("^--file=", "", script_arg[1]) else ""
cands <- c(arg_value("--project-root"), getwd(), dirname(getwd()),
           if (nzchar(script_file)) dirname(dirname(normalizePath(script_file))))
cands <- cands[vapply(cands, function(p) file.exists(file.path(p, "Results", "RMET_Results_20260912.csv")), logical(1))]
if (!length(cands)) stop("Run from the project folder or give --project-root.")
ROOT <- normalizePath(cands[1])
OUT <- normalizePath(arg_value("--output-dir", file.path(ROOT, "ToM4AI_AAAI27", "outputs")), mustWork = FALSE)
dir.create(OUT, recursive = TRUE, showWarnings = FALSE)
raw_path <- file.path(ROOT, "Results", "RMET_Results_20260912.csv")
raw_md5 <- unname(tools::md5sum(raw_path))

d <- read.csv(raw_path, stringsAsFactors = FALSE, check.names = FALSE,
              na.strings = c("", "NA", "NaN"), fileEncoding = "UTF-8-BOM")
nz <- function(x) tolower(trimws(as.character(x)))
fail <- !is.na(d$parse_error) & d$parse_error == "API_ERROR"
rate <- tapply(fail, d$model_label, mean)
d <- d[!d$model_label %in% names(rate)[rate > MAX_API_FAIL], ]
d <- d[!is.na(d$choice) & nzchar(trimws(d$choice)), ]
d$run <- as.integer(d[["repeat"]]) + 1L
d$correct <- nz(d$choice) == nz(d$correct_answer)
stopifnot(all(d$correct == (nz(d$is_correct) == "true")), all(d$run %in% 1:5))
short <- sub("^(azure|databricks)-", "", d$model_label)
d$developer <- ifelse(grepl("^gpt", short), "OpenAI", ifelse(grepl("^claude", short), "Anthropic",
               ifelse(grepl("^gemma", short), "Google", "Meta")))
d$cond <- ifelse(nz(d$definitions_shown) == "true", "with", "without")

# ---- Cells: model x item x condition ---------------------------------------------------
key <- function(...) paste(..., sep = "\034")
pair_disagree <- function(a) { if (length(a) < 2) return(NA_real_); p <- utils::combn(length(a), 2); mean(a[p[1, ]] != a[p[2, ]]) }
cells <- do.call(rbind, lapply(split(d, key(d$model_label, d$question_id, d$cond)), function(x) data.frame(
  model = x$model_label[1], developer = x$developer[1], item = x$question_id[1], cond = x$cond[1],
  n = nrow(x), acc = mean(x$correct), changed = length(unique(x$choice)) > 1,
  changed_norm = length(unique(nz(x$choice))) > 1, disagree = pair_disagree(x$choice),
  stable_wrong = length(unique(x$choice)) == 1 && !x$correct[1], wrong = sum(!x$correct))))
stopifnot(nrow(cells) == 21 * 72, all(cells$n %in% 4:5), identical(cells$changed, cells$changed_norm))

perm_p <- function(stat, x, y, B, seed, groups = NULL) {
  set.seed(seed); obs <- stat(x, y)
  sims <- replicate(B, stat(x, sample(y)))
  (sum(abs(sims) >= abs(obs) - 1e-12) + 1) / (B + 1)
}
spear <- function(x, y) cor(x, y, method = "spearman")
fmt_p <- function(p) if (p < .001) formatC(p, format = "e", digits = 1) else sub("^0", "", sprintf("%.3f", p))
res <- c("Exploratory analyses for the ToM4AI extended abstract (not in the HSSC manuscript)",
         paste("Raw file:", raw_path), paste("md5:", raw_md5), paste("Permutations per test:", B, " seed:", SEED), "")
say <- function(...) { s <- sprintf(...); res <<- c(res, s); cat(s, "\n") }

# ---- A1 Model-level stability across runs ---------------------------------------------------
run_acc <- tapply(d$correct, list(d$model_label, d$run), mean) * 100
spread <- apply(run_acc, 1, function(r) max(r) - min(r))
cross <- apply(run_acc, 1, function(r) any(r > HUMAN_PCT) && any(r < HUMAN_PCT))
taus <- c(); for (i in 1:4) for (j in (i + 1):5) taus <- c(taus, cor(run_acc[, i], run_acc[, j], method = "kendall"))
say("A1  Run-level accuracy: spread between a model's best and worst run %.1f to %.1f points (median %.1f).",
    min(spread), max(spread), median(spread))
say("    Models with runs on both sides of the adult mean (%.1f%%): %d of %d (%s).", HUMAN_PCT, sum(cross), length(cross),
    paste(sub("^(azure|databricks)-", "", names(cross)[cross]), collapse = ", "))
say("    Agreement of model rankings between runs: mean Kendall tau-b %.2f (range %.2f to %.2f; 10 pairs of runs).",
    mean(taus), min(taus), max(taus))

# ---- A2 Answer change by model ---------------------------------------------------------------
mod <- do.call(rbind, lapply(split(cells, cells$model), function(x) data.frame(
  model = x$model[1], developer = x$developer[1], accuracy_pct = 100 * mean(x$acc),
  changed_pct = 100 * mean(x$changed), disagree_pct = 100 * mean(x$disagree))))
mod$run_spread <- spread[mod$model]; mod <- cbind(mod, round(run_acc[mod$model, ], 2))
names(mod)[(ncol(mod) - 4):ncol(mod)] <- paste0("accuracy_run", 1:5)
say("A2  Any change across five requests: %.1f%% to %.1f%% of items; two-request disagreement: %.1f%% to %.1f%% of answer pairs.",
    min(mod$changed_pct), max(mod$changed_pct), min(mod$disagree_pct), max(mod$disagree_pct))
say("    The two measures rank models alike: Spearman rho = %.2f.", spear(mod$changed_pct, mod$disagree_pct))

# ---- A3 Accuracy versus answer change ----------------------------------------------------------
r_all <- spear(mod$accuracy_pct, mod$changed_pct)
say("A3  Accuracy vs answer change, all 21 models: rho = %.2f (permutation P = %s).", r_all,
    fmt_p(perm_p(spear, mod$accuracy_pct, mod$changed_pct, B, SEED)))
for (g in c("Anthropic", "OpenAI")) { s <- mod[mod$developer == g, ]
  say("    Within %s (n = %d): rho = %.2f (permutation P = %s).", g, nrow(s), spear(s$accuracy_pct, s$changed_pct),
      fmt_p(perm_p(spear, s$accuracy_pct, s$changed_pct, B, SEED))) }
o5 <- mod[mod$developer == "OpenAI" & !grepl("gpt-4", mod$model), ]
say("    Within the GPT-5 models only (n = %d; GPT-4o and GPT-4.1 excluded): rho = %.2f (permutation P = %s).",
    nrow(o5), spear(o5$accuracy_pct, o5$changed_pct), fmt_p(perm_p(spear, o5$accuracy_pct, o5$changed_pct, B, SEED)))

# ---- A4 OpenAI vs Anthropic ---------------------------------------------------------------------
oa <- mod[mod$developer %in% c("OpenAI", "Anthropic"), ]
diffm <- function(x, lab) mean(x[lab == "OpenAI"]) - mean(x[lab == "Anthropic"])
set.seed(SEED); obs <- diffm(oa$changed_pct, oa$developer)
sims <- replicate(B, diffm(oa$changed_pct, sample(oa$developer)))
say("A4  Answer change, OpenAI (n = %d) vs Anthropic (n = %d): %.1f%% vs %.1f%%, difference %.1f points (permutation P = %s).",
    sum(oa$developer == "OpenAI"), sum(oa$developer == "Anthropic"), mean(oa$changed_pct[oa$developer == "OpenAI"]),
    mean(oa$changed_pct[oa$developer == "Anthropic"]), obs, fmt_p((sum(abs(sims) >= abs(obs) - 1e-12) + 1) / (B + 1)))

# ---- A5 Item level --------------------------------------------------------------------------------
retention <- function(cs) {
  do.call(rbind, lapply(split(cs, cs$item), function(z) {
    rows <- d[d$question_id == z$item[1] & key(d$model_label, d$cond) %in% key(z$model, z$cond), ]
    opts <- nz(strsplit(rows$options[1], ",", fixed = TRUE)[[1]]); tgt <- nz(rows$correct_answer[1])
    pc <- t(vapply(split(rows, key(rows$model_label, rows$cond)), function(r)
      vapply(opts, function(o) mean(nz(r$choice) == o), numeric(1)), numeric(length(opts))))
    m <- colMeans(pc)
    data.frame(item = z$item[1], combos = nrow(pc), target_share = m[opts == tgt], max_foil_share = max(m[opts != tgt]),
               fails = m[opts == tgt] < .50 || max(m[opts != tgt]) > .25)
  }))
}
items <- aggregate(cbind(acc, changed) ~ item, cells, mean)
names(items) <- c("item", "accuracy", "change_rate")
ret <- retention(cells); stopifnot(all(ret$combos == 42))
items <- merge(items, ret[, c("item", "target_share", "max_foil_share", "fails")], by = "item")
items$item_number <- as.integer(sub("\\D+", "", items$item)); items <- items[order(items$item_number), ]
say("A5  Items, all models (partly coupled by construction): accuracy vs answer-change rate rho = %.2f (permutation P = %s).",
    spear(items$accuracy, items$change_rate), fmt_p(perm_p(spear, items$accuracy, items$change_rate, B, SEED)))
for (g in c("Anthropic", "OpenAI")) { ci <- aggregate(cbind(acc, changed) ~ item, cells[cells$developer == g, ], mean)
  say("    Using %s models only (also coupled): rho = %.2f.", g, spear(ci$acc, ci$changed)) }
xa <- aggregate(cbind(acc, changed) ~ item, cells[cells$developer == "Anthropic", ], mean)
xo <- aggregate(cbind(acc, changed) ~ item, cells[cells$developer == "OpenAI", ], mean)
xd <- merge(xa, xo, by = "item", suffixes = c("_anthropic", "_openai"))
r_ao <- spear(xd$acc_anthropic, xd$changed_openai); p_ao <- perm_p(spear, xd$acc_anthropic, xd$changed_openai, B, SEED)
r_oa <- spear(xd$acc_openai, xd$changed_anthropic); p_oa <- perm_p(spear, xd$acc_openai, xd$changed_anthropic, B, SEED)
say("    Decoupled: Anthropic item accuracy vs OpenAI answer change: rho = %.2f (permutation P = %s).", r_ao, fmt_p(p_ao))
say("    Decoupled: OpenAI item accuracy vs Anthropic answer change: rho = %.2f (permutation P = %s).", r_oa, fmt_p(p_oa))
f <- items$fails; dm <- function(x, lab) mean(x[lab]) - mean(x[!lab])
set.seed(SEED); obs <- dm(items$change_rate, f); sims <- replicate(B, dm(items$change_rate, sample(f)))
say("    Items failing the retention rule (%d) vs the other %d (partly coupled): answer change in %.1f%% vs %.1f%% of model-condition cells (permutation P = %s).",
    sum(f), sum(!f), 100 * mean(items$change_rate[f]), 100 * mean(items$change_rate[!f]),
    fmt_p((sum(abs(sims) >= abs(obs) - 1e-12) + 1) / (B + 1)))
wc <- cells[cells$wrong > 0, ]
say("    Error stability per cell: %d cells had any wrong answer; %.1f%% gave the same wrong word in every request (Anthropic %.1f%%, OpenAI %.1f%%).",
    nrow(wc), 100 * mean(wc$stable_wrong), 100 * mean(wc$stable_wrong[wc$developer == "Anthropic"]),
    100 * mean(wc$stable_wrong[wc$developer == "OpenAI"]))
stable_share <- sum(cells$wrong[cells$stable_wrong]) / sum(cells$wrong)
say("    Per answer (weights stable cells by their 4-5 wrong answers): %d wrong answers; %.1f%% from such cells.",
    sum(cells$wrong), 100 * stable_share)

# ---- A6 Robustness of the item-retention result -------------------------------------------------
fail_set <- items$item[items$fails]
subset_fail <- function(cs) { r <- retention(cs); r$item[r$fails] }
for (g in c("Anthropic", "OpenAI")) { s <- subset_fail(cells[cells$developer == g, ])
  say("A6  %s models only: %d items fail (%d also fail with all models).", g, length(s), sum(s %in% fail_set)) }
both <- intersect(subset_fail(cells[cells$developer == "Anthropic", ]), subset_fail(cells[cells$developer == "OpenAI", ]))
say("    Items failing with both developers' models separately: %d.", length(both))
for (cc in c("without", "with")) { s <- subset_fail(cells[cells$cond == cc, ])
  say("    %s definitions only: %d items fail.", tools::toTitleCase(cc), length(s)) }
loo <- vapply(unique(cells$model), function(m) length(subset_fail(cells[cells$model != m, ])), numeric(1))
say("    Leaving out one model at a time: %d to %d items fail.", min(loo), max(loo))

# ---- Save tables and Figure A1 -----------------------------------------------------------------
stopifnot(identical(raw_md5, unname(tools::md5sum(raw_path))))
write.csv(mod[order(-mod$accuracy_pct), ], file.path(OUT, "tom4ai_models.csv"), row.names = FALSE)
items <- merge(items, xd, by = "item"); items <- items[order(items$item_number), ]
write.csv(items, file.path(OUT, "tom4ai_items.csv"), row.names = FALSE)
writeLines(res, file.path(OUT, "tom4ai_analyses_results.txt"))

if (requireNamespace("ggplot2", quietly = TRUE)) {
  library(ggplot2)
  FONT <- "Arial"; W <- 3.3; H <- 3.4
  apa <- function(r) sub("^(-?)0\\.", "\\1.", sprintf("%.2f", r))
  minus <- function(x) gsub("-", "\u2212", x, fixed = TRUE)
  lab_ao <- minus(sprintf("A  Anthropic accuracy, OpenAI answer change: \u03c1 = %s", apa(r_ao)))
  lab_oa <- minus(sprintf("B  OpenAI accuracy, Anthropic answer change: \u03c1 = %s", apa(r_oa)))
  st <- factor(ifelse(items$fails, "Fails retention rule (11)", "Meets rule (25)"), levels = c("Fails retention rule (11)", "Meets rule (25)"))
  long <- rbind(data.frame(panel = lab_ao, x = items$acc_anthropic, y = items$changed_openai, status = st),
                data.frame(panel = lab_oa, x = items$acc_openai, y = items$changed_anthropic, status = st))
  long$panel <- factor(long$panel, levels = c(lab_ao, lab_oa))
  p <- ggplot(long, aes(100 * x, 100 * y)) +
    geom_point(aes(shape = status, fill = status, colour = status), size = 1.6, stroke = 0.45) +
    facet_wrap(~panel, ncol = 1) +
    scale_shape_manual(values = c(24, 21), name = NULL) +
    scale_fill_manual(values = c("#AEDCC4", "#A9CBEA"), name = NULL) +
    scale_colour_manual(values = c("#2E8B62", "#2F6FA8"), name = NULL) +
    scale_x_continuous(limits = c(0, 100), breaks = seq(0, 100, 20), expand = expansion(add = 2.5)) +
    scale_y_continuous(limits = c(0, NA), expand = expansion(mult = c(.04, .08))) +
    labs(x = "Item accuracy (% correct)", y = "Model-condition cells with answer changes (%)") +
    theme_minimal(base_size = 7, base_family = FONT) +
    theme(panel.grid.minor = element_blank(), panel.grid.major.x = element_blank(),
          panel.grid.major.y = element_line(colour = "#E5E8EC", linewidth = 0.3),
          axis.line = element_line(colour = "#C6CCD3", linewidth = 0.3),
          strip.text = element_text(colour = "#20272D", size = 6.6, hjust = 0), panel.spacing.y = unit(6, "pt"),
          axis.text = element_text(colour = "#59616B", size = 6.8), axis.title = element_text(colour = "#20272D", size = 7),
          legend.text = element_text(colour = "#59616B", size = 6.8), legend.key.size = unit(7, "pt"),
          legend.position = "bottom", legend.margin = margin(0, 0, 0, 0),
          legend.background = element_blank(), plot.margin = margin(3, 5, 2, 2))
  is_mac <- Sys.info()[["sysname"]] == "Darwin"
  png_file <- file.path(OUT, "FigA1_items.png")
  if (requireNamespace("ragg", quietly = TRUE)) ragg::agg_png(png_file, width = W, height = H, units = "in", res = 600) else
    grDevices::png(png_file, width = W, height = H, units = "in", res = 600, type = if (is_mac) "quartz" else "cairo")
  print(p); invisible(dev.off())
  if (is_mac) grDevices::quartz(type = "pdf", file = file.path(OUT, "FigA1_items.pdf"), width = W, height = H) else
    grDevices::cairo_pdf(file.path(OUT, "FigA1_items.pdf"), width = W, height = H, family = FONT)
  print(p); invisible(dev.off())
}
message("Results written to ", OUT)

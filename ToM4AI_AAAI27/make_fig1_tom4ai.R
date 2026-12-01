# Figure 1 for the ToM4AI (AAAI-27) extended abstract:
# RMET accuracy versus answer change for 21 LLMs, coloured by developer.
#
# Run from the project root (the folder that contains Results/):
#   Rscript ToM4AI_AAAI27/make_fig1_tom4ai.R
# Options:
#   --project-root PATH   project folder, if the script is not run from it
#   --output-dir PATH     where to write the files (default: <project root>/ToM4AI_AAAI27/outputs)
#
# Needs R >= 4.1 and ggplot2 (>= 3.4). Uses ragg for the PNG when it is installed.
# Every plotted value is recomputed from the raw RMET file with the same rules as
# Analysis_script/15_final_manuscript_figures.R (HSSC Fig. 4), then compared with
# Analysis_output/Final_figure_data/Fig4_rmet_by_model.csv when that file exists.
# External constants: adult general-population mean 26.2 of 36 (SD 3.6, n = 122;
# Baron-Cohen et al., 2001, Table 3) and the item-retention rule on p. 244.
#
# Outputs (in the output folder):
#   Fig1_rmet_tom4ai.png   600 dpi, 2.904 x 1.672 in, inserted in Word at 100% (text >= 7 pt)
#   Fig1_rmet_tom4ai.pdf   vector copy for viewing. Do not embed it in the submission: the
#                          rho and plus-minus signs are stored as a CID font, which the AAAI
#                          template asks authors to avoid inside embedded graphics
#   Fig1_rmet_tom4ai_data.csv        one row per model: the plotted values
#   Fig1_rmet_tom4ai_numbers.txt     values quoted in the abstract, recomputed and checked

suppressPackageStartupMessages(library(ggplot2))
# The labels use \u03c1 and \u00b1; switch to a UTF-8 locale if R was started without one.
if (!isTRUE(l10n_info()[["UTF-8"]])) for (loc in c("C.UTF-8", "en_US.UTF-8", "en_AU.UTF-8"))
  if (nzchar(suppressWarnings(Sys.setlocale("LC_CTYPE", loc)))) break

# ---- Settings -------------------------------------------------------------------
FONT       <- "Arial"   # the manuscript figures use Arial
WIDTH_IN   <- 2.904     # size as placed in the paper (no scaling in Word), so all text prints at >= 7 pt
HEIGHT_IN  <- 1.672
DPI        <- 600
SHOW_BAND  <- TRUE      # shade the adult mean +/- 1 SD
LABEL_EXTREMES <- TRUE  # name the models with the least and most answer change
SHOW_RHO   <- FALSE     # the pooled rho hides opposite patterns within developers, so it is off by default
MAX_API_FAIL <- 0.50    # exclude a model only if MORE than 50% of its calls failed
HUMAN_MEAN <- 26.2; HUMAN_SD <- 3.6; N_ITEMS <- 36

# ---- Locate the project ----------------------------------------------------------
args <- commandArgs(trailingOnly = TRUE)
arg_value <- function(flag, default = NULL) {
  i <- match(flag, args)
  if (is.na(i)) return(default)
  if (i == length(args)) stop("Missing value after ", flag)
  args[i + 1L]
}
script_arg  <- grep("^--file=", commandArgs(), value = TRUE)
script_file <- if (length(script_arg)) sub("^--file=", "", script_arg[1]) else ""
candidates  <- c(arg_value("--project-root"), getwd(), dirname(getwd()),
                 if (nzchar(script_file)) dirname(dirname(normalizePath(script_file))))
candidates  <- candidates[vapply(candidates, function(p)
  file.exists(file.path(p, "Results", "RMET_Results_20260912.csv")), logical(1))]
if (!length(candidates)) stop("Run from the project folder or give --project-root.")
ROOT <- normalizePath(candidates[1])
OUT  <- normalizePath(arg_value("--output-dir", file.path(ROOT, "ToM4AI_AAAI27", "outputs")), mustWork = FALSE)
dir.create(OUT, recursive = TRUE, showWarnings = FALSE)

read_csv  <- function(path) read.csv(path, stringsAsFactors = FALSE, check.names = FALSE,
                                     na.strings = c("", "NA", "NaN"), fileEncoding = "UTF-8-BOM")
normalise <- function(x) tolower(trimws(as.character(x)))
check <- function(name, ok, detail = "") {
  if (!isTRUE(ok)) stop("Check failed: ", name, if (nzchar(detail)) paste0(" (", detail, ")"), call. = FALSE)
  message("ok  ", name)
}

# ---- Raw data and exclusions (as in 15_final_manuscript_figures.R) -----------------
raw_path <- file.path(ROOT, "Results", "RMET_Results_20260912.csv")
raw_md5  <- unname(tools::md5sum(raw_path))
rm_all   <- read_csv(raw_path)
failure  <- !is.na(rm_all$parse_error) & rm_all$parse_error == "API_ERROR"
fail_rate <- tapply(failure, rm_all$model_label, mean)
excluded <- names(fail_rate)[fail_rate > MAX_API_FAIL]
rm <- rm_all[!rm_all$model_label %in% excluded, ]
calls <- nrow(rm)
valid <- !is.na(rm$choice) & nzchar(trimws(rm$choice))
rc <- rm[valid, ]
rc$run <- as.integer(rc[["repeat"]]) + 1L
check("Run identifiers are 1 to 5", all(rc$run %in% 1:5))
rc$correct <- normalise(rc$choice) == normalise(rc$correct_answer)
check("Correctness matches the raw answer key", all(rc$correct == (normalise(rc$is_correct) == "true")))
in_options <- vapply(seq_len(nrow(rc)), function(i)
  normalise(rc$choice[i]) %in% normalise(strsplit(rc$options[i], ",", fixed = TRUE)[[1]]), logical(1))
check("Every answer is one of the four listed words", all(in_options))

# ---- Model-level values ------------------------------------------------------------
key <- function(d, cols) do.call(paste, c(d[cols], sep = "\034"))
cells <- split(seq_len(nrow(rc)), key(rc, c("model_label", "question_id", "definitions_shown")))
prof <- do.call(rbind, lapply(cells, function(i) data.frame(
  model = rc$model_label[i[1]], question = rc$question_id[i[1]], condition = rc$definitions_shown[i[1]],
  accuracy = mean(rc$correct[i]), changed = length(unique(rc$choice[i])) > 1, n_valid = length(i))))
fig <- do.call(rbind, lapply(split(prof, prof$model), function(x) data.frame(
  model = x$model[1],
  accuracy_pct = 100 * mean(x$accuracy),
  items_changed_pct = 100 * mean(x$changed),
  item_condition_combinations = nrow(x),
  combinations_with_four_valid_responses = sum(x$n_valid == 4),
  valid_responses = sum(x$n_valid),
  accuracy_pct_without_definitions = 100 * mean(x$accuracy[normalise(x$condition) == "false"]),
  accuracy_pct_with_definitions    = 100 * mean(x$accuracy[normalise(x$condition) == "true"]),
  changed_pct_without_definitions  = 100 * mean(x$changed[normalise(x$condition) == "false"]),
  changed_pct_with_definitions     = 100 * mean(x$changed[normalise(x$condition) == "true"]))))
rownames(fig) <- NULL
check("21 models after exclusions", nrow(fig) == 21, paste(nrow(fig), "models"))
check("Each model has 36 items in both conditions", all(fig$item_condition_combinations == 72))
check("Each item-condition cell has four or five scored answers", all(prof$n_valid %in% 4:5))

short <- sub("^(azure|databricks)-", "", fig$model)
DISPLAY <- c("gpt-4o" = "GPT-4o", "gpt-4.1" = "GPT-4.1", "gpt-5" = "GPT-5", "gpt-5.1" = "GPT-5.1",
  "gpt-5.2" = "GPT-5.2", "gpt-5.4" = "GPT-5.4", "gpt-5.5" = "GPT-5.5", "gpt-5.6-sol" = "GPT-5.6-sol",
  "claude-opus-4-1" = "Claude Opus 4.1", "claude-sonnet-4-5" = "Claude Sonnet 4.5",
  "claude-haiku-4-5" = "Claude Haiku 4.5", "claude-opus-4-5" = "Claude Opus 4.5",
  "claude-opus-4-6" = "Claude Opus 4.6", "claude-sonnet-4-6" = "Claude Sonnet 4.6",
  "claude-opus-4-7" = "Claude Opus 4.7", "claude-opus-4-8" = "Claude Opus 4.8",
  "claude-opus-5" = "Claude Opus 5", "claude-fable-5" = "Claude Fable 5",
  "claude-fable-5-1" = "Claude Fable 5.1", "gemma-3-12b" = "Gemma 3 12B",
  "llama-4-maverick" = "Llama 4 Maverick")
fig$display <- unname(DISPLAY[short])
check("Every model has a display name", !anyNA(fig$display), paste(fig$model[is.na(fig$display)], collapse = ", "))
fig$developer <- ifelse(grepl("^gpt", short), "OpenAI", ifelse(grepl("^claude", short), "Anthropic",
                 ifelse(grepl("^gemma", short), "Google", ifelse(grepl("llama", short), "Meta", NA))))
check("Every model has a developer", !anyNA(fig$developer))
fig$access_route <- ifelse(grepl("^azure-", fig$model), "Azure OpenAI", "Databricks")
fig$score_of_36 <- fig$accuracy_pct * N_ITEMS / 100

# ---- Compare with the archived HSSC Figure 4 data ---------------------------------------
ref_path <- file.path(ROOT, "Analysis_output", "Final_figure_data", "Fig4_rmet_by_model.csv")
if (file.exists(ref_path)) {
  ref <- read_csv(ref_path)
  ref <- ref[match(fig$model, ref$model), ]
  check("Same models as HSSC Figure 4", !anyNA(ref$model))
  for (col in c("accuracy_pct", "items_changed_pct", "item_condition_combinations",
                "combinations_with_four_valid_responses", "valid_responses"))
    check(paste("Matches HSSC Figure 4 data:", col), max(abs(fig[[col]] - ref[[col]])) <= 1e-9)
} else message("note: ", ref_path, " not found; comparison with HSSC Figure 4 skipped")

# ---- Item-retention rule (Baron-Cohen et al., 2001, p. 244) -----------------------------
# Per model and condition: share of scored answers choosing each word; then the
# equal-weight mean over the 42 model-condition combinations; retain an item if
# the target share is at least .50 and no single foil exceeds .25.
mc <- split(seq_len(nrow(rc)), key(rc, c("model_label", "definitions_shown")))
items <- sort(unique(rc$question_id))
share <- do.call(rbind, lapply(items, function(q) {
  rows <- rc[rc$question_id == q, ]
  opts <- normalise(strsplit(rows$options[1], ",", fixed = TRUE)[[1]])
  target <- normalise(rows$correct_answer[1])
  per_combo <- t(vapply(split(rows, key(rows, c("model_label", "definitions_shown"))), function(r)
    vapply(opts, function(o) mean(normalise(r$choice) == o), numeric(1)), numeric(length(opts))))
  m <- colMeans(per_combo)
  data.frame(item = q, combos = nrow(per_combo), target_share = m[opts == target],
             max_foil_share = max(m[opts != target]))
}))
check("Item shares use 42 model-condition combinations", all(share$combos == 42))
share$retained <- share$target_share >= .50 & share$max_foil_share <= .25

# ---- Values quoted in the abstract: recompute and compare at reported precision ----------
rho <- cor(round(fig$accuracy_pct, 12), round(fig$items_changed_pct, 12), method = "spearman")
lo <- fig[which.min(fig$items_changed_pct), ]; hi <- fig[which.max(fig$items_changed_pct), ]
dev_mean <- tapply(fig$items_changed_pct, fig$developer, mean)
quoted <- list(
  list("Models", nrow(fig), 21, 0),
  list("Calls after exclusions", calls, 7560, 0),
  list("Calls with a scored answer", sum(valid), 7552, 0),
  list("Mean accuracy (%)", mean(fig$accuracy_pct), 74, 0),
  list("Mean score (of 36)", mean(fig$score_of_36), 26.7, 1),
  list("SD of scores across models", sd(fig$score_of_36), 3.7, 1),
  list("Accuracy without definitions (%)", mean(fig$accuracy_pct_without_definitions), 74.2, 1),
  list("Accuracy with definitions (%)", mean(fig$accuracy_pct_with_definitions), 74.1, 1),
  list("Answer change without definitions (%)", mean(fig$changed_pct_without_definitions), 11.2, 1),
  list("Answer change with definitions (%)", mean(fig$changed_pct_with_definitions), 14.4, 1),
  list(paste0("Least answer change (%): ", lo$display), lo$items_changed_pct, 1.4, 1),
  list(paste0("Most answer change (%): ", hi$display), hi$items_changed_pct, 33.3, 1),
  list("OpenAI mean answer change (%)", dev_mean[["OpenAI"]], 22.9, 1),
  list("Anthropic mean answer change (%)", dev_mean[["Anthropic"]], 5.8, 1),
  list("Spearman rho, accuracy vs answer change", rho, 0.05, 2),
  list("Items failing the retention rule", sum(!share$retained), 11, 0),
  list("  ... with target share below .50", sum(share$target_share < .50), 6, 0))
lines <- vapply(quoted, function(q) {
  ok <- isTRUE(all.equal(round(q[[2]], q[[4]]), q[[3]]))
  sprintf("%-8s %-46s computed %10.4f   reported %s", if (ok) "OK" else "MISMATCH", q[[1]], q[[2]], format(q[[3]]))
}, character(1))
extremes_within_one_item <- c(abs(lo$score_of_36 - HUMAN_MEAN), abs(hi$score_of_36 - HUMAN_MEAN))
lines <- c(lines, sprintf("%-8s %-46s %.2f and %.2f items from the adult mean",
  if (all(extremes_within_one_item < 1)) "OK" else "MISMATCH",
  "Least and most changeable models within 1 item", extremes_within_one_item[1], extremes_within_one_item[2]))
writeLines(c(paste("Recomputed from", raw_path), paste("md5", raw_md5), "", lines),
           file.path(OUT, "Fig1_rmet_tom4ai_numbers.txt"))
cat(lines, sep = "\n")
if (any(startsWith(lines, "MISMATCH"))) warning("Some quoted values do not match; see Fig1_rmet_tom4ai_numbers.txt")

# ---- Plot -----------------------------------------------------------------------------
GROUPS <- c("Anthropic", "OpenAI", "Google, Meta")
fig$group <- ifelse(fig$developer %in% c("Google", "Meta"), "Google, Meta", fig$developer)
counts <- table(factor(fig$group, levels = GROUPS))
fig$group <- factor(fig$group, levels = GROUPS, labels = sprintf("%s (%d)", GROUPS, counts))
lv <- levels(fig$group)
FILL  <- setNames(c("#A9CBEA", "#AEDCC4", "#D9DDE2"), lv)   # pastel blue, green, grey
EDGE  <- setNames(c("#2F6FA8", "#2E8B62", "#6F7882"), lv)
SHAPE <- setNames(c(21, 24, 22), lv)
INK <- "#20272D"; SEC <- "#59616B"; GRID <- "#E5E8EC"; AXIS <- "#C6CCD3"; BAND <- "#EEF1F4"
apa <- function(r) sub("^(-?)0\\.", "\\1.", sprintf("%.2f", r))
mean_pct <- 100 * HUMAN_MEAN / N_ITEMS
band <- 100 * (HUMAN_MEAN + c(-1, 1) * HUMAN_SD) / N_ITEMS
pt <- ggplot2::.pt

p <- ggplot(fig, aes(accuracy_pct, items_changed_pct))
if (SHOW_BAND) p <- p + annotate("rect", xmin = band[1], xmax = band[2], ymin = -Inf, ymax = Inf, fill = BAND)
p <- p +
  geom_hline(yintercept = seq(10, 40, 10), colour = GRID, linewidth = 0.3) +  # gridlines drawn over the band
  geom_vline(xintercept = mean_pct, colour = SEC, linewidth = 0.35, linetype = "32") +
  geom_point(aes(shape = group, fill = group, colour = group), size = 1.5, stroke = 0.4) +
  scale_shape_manual(values = SHAPE, name = NULL) +
  scale_fill_manual(values = FILL, name = NULL) +
  scale_colour_manual(values = EDGE, name = NULL) +
  scale_x_continuous(limits = c(40, 92), breaks = seq(40, 90, 10), expand = c(0, 0)) +
  scale_y_continuous(limits = c(0, 40), breaks = seq(0, 40, 10), expand = c(0, 0)) +
  labs(x = "Accuracy (% correct)", y = "Items with answer changes (%)") +
  annotate("text", x = mean_pct - 0.7, y = 39.4, hjust = 1, vjust = 1, family = FONT, size = 7 / pt,
           colour = SEC, lineheight = 0.9,
           label = if (SHOW_BAND) "Adult mean\n\u00b1 1 SD" else "Adult mean") +
  theme_minimal(base_size = 7, base_family = FONT) +
  theme(panel.grid = element_blank(),
        axis.line = element_line(colour = AXIS, linewidth = 0.3),
        axis.ticks.x = element_line(colour = AXIS, linewidth = 0.3),
        axis.ticks.length.x = unit(1.5, "pt"),
        axis.text = element_text(colour = SEC, size = 7),
        axis.title = element_text(colour = INK, size = 7.2),
        legend.text = element_text(colour = SEC, size = 7),
        legend.key.size = unit(6.5, "pt"), legend.spacing.y = unit(0, "pt"),
        legend.background = element_blank(), legend.margin = margin(0, 0, 0, 0),
        plot.margin = margin(5, 5, 2, 2))
inside <- c(0.012, 0.985)   # legend at top left
if (utils::packageVersion("ggplot2") >= "3.5.0") {
  p <- p + theme(legend.position = "inside", legend.position.inside = inside, legend.justification = c(0, 1))
} else {
  p <- p + theme(legend.position = inside, legend.justification = c(0, 1))
}
if (SHOW_RHO) p <- p + annotate("text", x = 41, y = 39.4, hjust = 0, vjust = 1, family = FONT, size = 7 / pt,
  colour = INK, label = sprintf("Spearman's \u03c1 = %s", apa(rho)))
if (LABEL_EXTREMES) {
  p <- p +
    annotate("text", x = hi$accuracy_pct + 1.3, y = hi$items_changed_pct, label = hi$display, hjust = 0,
             vjust = 0.5, family = FONT, size = 7 / pt, colour = INK) +
    annotate("text", x = lo$accuracy_pct - 1.3, y = lo$items_changed_pct, label = lo$display, hjust = 1,
             vjust = 0.2, family = FONT, size = 7 / pt, colour = INK)
}

# ---- Save -------------------------------------------------------------------------------
is_mac <- Sys.info()[["sysname"]] == "Darwin"
png_file <- file.path(OUT, "Fig1_rmet_tom4ai.png")
pdf_file <- file.path(OUT, "Fig1_rmet_tom4ai.pdf")
if (requireNamespace("ragg", quietly = TRUE)) {
  ragg::agg_png(png_file, width = WIDTH_IN, height = HEIGHT_IN, units = "in", res = DPI)
} else {
  grDevices::png(png_file, width = WIDTH_IN, height = HEIGHT_IN, units = "in", res = DPI,
                 type = if (is_mac) "quartz" else "cairo")
}
print(p); invisible(dev.off())
if (is_mac) {
  grDevices::quartz(type = "pdf", file = pdf_file, width = WIDTH_IN, height = HEIGHT_IN, family = FONT)
} else {
  grDevices::cairo_pdf(pdf_file, width = WIDTH_IN, height = HEIGHT_IN, family = FONT)
}
print(p); invisible(dev.off())

out <- fig[order(-fig$accuracy_pct), c("display", "developer", "access_route", "model", "accuracy_pct",
  "score_of_36", "items_changed_pct", "accuracy_pct_without_definitions", "accuracy_pct_with_definitions",
  "changed_pct_without_definitions", "changed_pct_with_definitions", "valid_responses",
  "combinations_with_four_valid_responses")]
write.csv(out, file.path(OUT, "Fig1_rmet_tom4ai_data.csv"), row.names = FALSE)
check("Raw file unchanged", identical(raw_md5, unname(tools::md5sum(raw_path))))
message("Wrote ", png_file, ", ", pdf_file, " and the data and numbers files to ", OUT)

prices <- read.csv("lab_prices.csv", fileEncoding = "UTF-8-BOM",
                   colClasses = c("character", "numeric", "numeric"))
cash <- 1000
shares <- 0
fee_rate <- 0.001

for (day in seq_len(nrow(prices))) {
  opening <- prices$open[day]
  closing <- prices$close[day]
  if (!is.finite(opening) || opening <= 0 ||
      !is.finite(closing) || closing <= 0)
    stop("Bad price on ", prices$date[day])

  # The plan is fixed before day 1.
  trade <- 0
  if (day == 2) trade <- 5
  if (day == 5) trade <- -5

  fee <- abs(trade) * opening * fee_rate
  cash <- cash - trade * opening - fee
  shares <- shares + trade
  equity <- cash + shares * closing

  returns <- "NA NA"
  if (day > 1) {
    ratio <- closing / prices$close[day - 1]
    returns <- sprintf("%.2f %.2f", 100 * (ratio - 1), 100 * log(ratio))
  }
  cat(sprintf("%s %d %d %.2f %.2f %.2f %s\n",
              prices$date[day], trade, shares,
              fee, cash, equity, returns))
}

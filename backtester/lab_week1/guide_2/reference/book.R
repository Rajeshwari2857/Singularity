# Run from the Guide02 folder (or a test folder). Rows are in arrival order.
emit <- function(...) cat(paste(...), "\n", sep = "")
book <- data.frame(id = character(), side = character(),
                   price = integer(), qty = integer())
seen <- character()

for (line in readLines("orders.txt", encoding = "UTF-8", warn = FALSE)) {
  line <- trimws(sub("^\ufeff", "", line))
  if (!nzchar(line)) next
  x <- strsplit(line, "[[:space:]]+")[[1]]
  kind <- x[1]
  id <- x[2]
  if (!(kind %in% c("L", "M", "X"))) stop("Bad row: ", line)

  if (kind == "X") {
    j <- match(id, book$id)
    if (is.na(j)) {
      emit("REJECT", id)
    } else {
      emit("CANCEL", id, book$qty[j])
      book <- book[-j, ]
    }
    next
  }

  if (id %in% seen) {
    emit("REJECT", id)
    next
  }
  seen <- c(seen, id)
  side <- x[3]
  price <- as.integer(x[4])
  left <- as.integer(x[5])
  sign <- if (side == "B") 1 else -1

  while (left > 0) {
    opp <- which(book$side != side)
    if (!length(opp)) break
    # which.min returns the first minimum, so the earliest order wins a tie.
    j <- opp[which.min(sign * book$price[opp])]
    p <- book$price[j]
    if (kind == "L" && sign * p > sign * price) break
    size <- min(left, book$qty[j])
    emit("FILL", id, book$id[j], p, size)
    left <- left - size
    book$qty[j] <- book$qty[j] - size
    if (book$qty[j] == 0) book <- book[-j, ]
  }

  if (left > 0 && kind == "L") {
    book <- rbind(book, data.frame(id = id, side = side,
                                   price = price, qty = left))
    emit("REST", id, price, left)
  } else if (left > 0) {
    emit("EXPIRE", id, left)
  }
}

for (i in seq_len(nrow(book))) {
  emit("OPEN", book$id[i], book$side[i], book$price[i], book$qty[i])
}

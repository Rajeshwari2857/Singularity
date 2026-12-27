use std::fs;

fn main() {
    let data = fs::read_to_string("lab_prices.csv").expect("Missing lab_prices.csv");
    let mut cash = 1000.0;
    let mut shares = 0;
    let mut previous = 0.0;
    let rate = 0.001;

    for (i, line) in data.lines().skip(1).enumerate() {
        let day = i + 1;
        let fields: Vec<&str> = line.split(',').collect();
        let date = fields[0];
        let open: f64 = fields[1].parse().expect("Open is not a number");
        let close: f64 = fields[2].parse().expect("Close is not a number");
        if !(open.is_finite() && open > 0.0 && close.is_finite() && close > 0.0) {
            panic!("Bad price on {}", date);
        }

        // The plan is fixed before day 1.
        let mut trade: i32 = 0;
        if day == 2 { trade = 5; }
        if day == 5 { trade = -5; }

        let fee = trade.abs() as f64 * open * rate;
        cash -= trade as f64 * open + fee;
        shares += trade;
        let equity = cash + shares as f64 * close;

        let mut returns = String::from("NA NA");
        if day > 1 {
            let ratio = close / previous;
            returns = format!("{:.2} {:.2}", 100.0 * (ratio - 1.0), 100.0 * ratio.ln());
        }
        println!("{date} {trade} {shares} {fee:.2} {cash:.2} {equity:.2} {returns}");
        previous = close;
    }
}

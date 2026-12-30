// Run from the Guide02 folder (or a test folder). Rows are in arrival order.
use std::{collections::HashSet, fs};

struct Order<'a> { id: &'a str, side: &'a str, price: i32, qty: i32 }

fn main() {
    let data = fs::read_to_string("orders.txt").expect("Missing orders.txt");
    let data = data.trim_start_matches('\u{feff}');
    let mut book: Vec<Order> = Vec::new();   // kept in arrival order
    let mut seen = HashSet::new();

    for row in data.lines().filter(|s| !s.trim().is_empty()) {
        let x: Vec<&str> = row.split_whitespace().collect();
        let kind = x[0];
        if !["L", "M", "X"].contains(&kind) || x.len() < 2 {
            panic!("Bad row: {}", row);
        }
        let id = x[1];

        if kind == "X" {
            if let Some(j) = book.iter().position(|o| o.id == id) {
                println!("CANCEL {} {}", id, book.remove(j).qty);
            } else {
                println!("REJECT {}", id);
            }
            continue;
        }

        if !seen.insert(id) {
            println!("REJECT {}", id);
            continue;
        }
        let side = x[2];
        let price: i32 = x[3].parse().expect("Price is not a whole number");
        let mut left: i32 = x[4].parse().expect("Quantity is not a whole number");
        let sign = if side == "B" { 1 } else { -1 };

        while left > 0 {
            // min_by_key returns the first minimum, so the earliest order wins a tie.
            let best = book.iter().enumerate()
                .filter(|(_, o)| o.side != side)
                .min_by_key(|(_, o)| sign * o.price);
            let Some((j, order)) = best else { break };
            let p = order.price;
            if kind == "L" && sign * p > sign * price { break; }
            let size = left.min(order.qty);
            println!("FILL {} {} {} {}", id, order.id, p, size);
            left -= size;
            book[j].qty -= size;
            // remove keeps the other orders in their original order.
            if book[j].qty == 0 { book.remove(j); }
        }

        if left > 0 && kind == "L" {
            book.push(Order { id, side, price, qty: left });
            println!("REST {} {} {}", id, price, left);
        } else if left > 0 {
            println!("EXPIRE {} {}", id, left);
        }
    }
    for o in &book {
        println!("OPEN {} {} {} {}", o.id, o.side, o.price, o.qty);
    }
}

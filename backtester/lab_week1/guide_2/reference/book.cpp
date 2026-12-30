// Run from the Guide02 folder (or a test folder). Rows are in arrival order.
#include <algorithm>
#include <fstream>
#include <iostream>
#include <set>
#include <sstream>
#include <vector>
using namespace std;

struct Order { string id, side; int price, qty; };

int main() {
    ifstream file("orders.txt");
    if (!file) { cerr << "Missing orders.txt\n"; return 1; }
    vector<Order> book;   // kept in arrival order
    set<string> seen;
    string line;
    while (getline(file, line)) {
        if (line.rfind("\xEF\xBB\xBF", 0) == 0) line = line.substr(3);  // skip a BOM
        istringstream row(line);
        string kind, id, side;
        int price = 0, left = 0;
        if (!(row >> kind)) continue;  // blank line
        if ((kind != "L" && kind != "M" && kind != "X") || !(row >> id)) {
            cerr << "Bad row: " << line << "\n";
            return 1;
        }

        if (kind == "X") {
            auto j = find_if(book.begin(), book.end(),
                             [&](const Order& o) { return o.id == id; });
            if (j == book.end()) cout << "REJECT " << id << "\n";
            else {
                cout << "CANCEL " << id << " " << j->qty << "\n";
                book.erase(j);
            }
            continue;
        }

        if (!(row >> side >> price >> left)) {
            cerr << "Bad row: " << line << "\n";
            return 1;
        }
        if (!seen.insert(id).second) {
            cout << "REJECT " << id << "\n";
            continue;
        }
        bool buy = side == "B";

        while (left > 0) {
            auto best = book.end();
            for (auto j = book.begin(); j != book.end(); ++j) {
                if (j->side == side) continue;
                // Only a strictly better price replaces the current best,
                // so the earliest order wins a tie.
                if (best == book.end() ||
                    (buy ? j->price < best->price : j->price > best->price))
                    best = j;
            }
            if (best == book.end()) break;
            int p = best->price;
            if (kind == "L" && (buy ? p > price : p < price)) break;
            int size = min(left, best->qty);
            cout << "FILL " << id << " " << best->id << " " << p << " " << size << "\n";
            left -= size;
            best->qty -= size;
            if (best->qty == 0) book.erase(best);
        }

        if (left > 0 && kind == "L") {
            book.push_back({id, side, price, left});
            cout << "REST " << id << " " << price << " " << left << "\n";
        } else if (left > 0) {
            cout << "EXPIRE " << id << " " << left << "\n";
        }
    }
    for (const auto& o : book)
        cout << "OPEN " << o.id << " " << o.side << " " << o.price << " " << o.qty << "\n";
}

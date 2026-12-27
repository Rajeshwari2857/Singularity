#include <cmath>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <sstream>
using namespace std;

int main() {
    ifstream file("lab_prices.csv");
    if (!file) { cerr << "Missing lab_prices.csv\n"; return 1; }
    string line, date, a, b;
    getline(file, line);  // skip the header
    int day = 0, shares = 0;
    double cash = 1000, previous = 0, rate = 0.001;
    cout << fixed << setprecision(2);
    while (getline(file, line)) {
        istringstream row(line);
        getline(row, date, ',');
        getline(row, a, ',');
        getline(row, b);
        double open = stod(a), close = stod(b);
        if (!isfinite(open) || !isfinite(close) || open <= 0 || close <= 0) {
            cerr << "Bad price on " << date << "\n";
            return 1;
        }
        ++day;
        // The plan is fixed before day 1.
        int trade = 0;
        if (day == 2) trade = 5;
        if (day == 5) trade = -5;
        double fee = abs(trade) * open * rate;
        cash -= trade * open + fee;
        shares += trade;
        double equity = cash + shares * close;
        cout << date << " " << trade << " " << shares << " "
             << fee << " " << cash << " " << equity << " ";
        if (day == 1) cout << "NA NA";
        else {
            double ratio = close / previous;
            cout << 100 * (ratio - 1) << " " << 100 * log(ratio);
        }
        cout << "\n";
        previous = close;
    }
}

#include <sstream>
#include <fstream>
#include <iostream>

#include "src/bezier/parser/Parser.h"


int main(int argc, char** argv) {
    // bezier <file> does the command from the file and prints the result
    if (argc != 2) {
        std::cerr << "Usage: bezier <file>" << std::endl;
        return 1;
    }

    try {
        std::ifstream ifs(argv[1]);
        if (!ifs.is_open()) {
            throw std::runtime_error("File cannot be opened");
        }
        // printed only when everything is calculated
        std::ostringstream result;
        Parser(ifs).parse().run(result);
        std::cout << result.str();
        return 0;
    } catch (const std::exception& error) {
        std::cerr << error.what() << std::endl;
        return 1;
    }
}

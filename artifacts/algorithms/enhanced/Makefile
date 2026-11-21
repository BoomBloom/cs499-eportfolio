CXX = clang++
CXXFLAGS = -std=c++20 -O3 -Wall -Wextra -pedantic -Iinclude
SRC_DIR = src
INC_DIR = include
TEST_DIR = tests
OBJ_DIR = obj
BIN_DIR = bin

COMMON_SRCS = $(SRC_DIR)/AVLTree.cpp \
              $(SRC_DIR)/BinarySearchTree.cpp \
              $(SRC_DIR)/CourseGraph.cpp \
              $(SRC_DIR)/AdvisingSystem.cpp \
              $(SRC_DIR)/Benchmark.cpp

COMMON_OBJS = $(patsubst $(SRC_DIR)/%.cpp, $(OBJ_DIR)/%.o, $(COMMON_SRCS))

TARGET_APP = $(BIN_DIR)/advising_system
TARGET_TEST = $(BIN_DIR)/test_suite
TARGET_BENCH = $(BIN_DIR)/benchmark

.PHONY: all test benchmark clean

all: $(TARGET_APP) $(TARGET_TEST) $(TARGET_BENCH)

$(OBJ_DIR):
	mkdir -p $(OBJ_DIR)

$(BIN_DIR):
	mkdir -p $(BIN_DIR)

$(OBJ_DIR)/%.o: $(SRC_DIR)/%.cpp | $(OBJ_DIR)
	$(CXX) $(CXXFLAGS) -c $< -o $@

$(TARGET_APP): $(COMMON_OBJS) $(OBJ_DIR)/main.o | $(BIN_DIR)
	$(CXX) $(CXXFLAGS) $^ -o $@

$(TARGET_TEST): $(COMMON_OBJS) $(OBJ_DIR)/test_suite.o | $(BIN_DIR)
	$(CXX) $(CXXFLAGS) $^ -o $@

$(TARGET_BENCH): $(COMMON_OBJS) $(OBJ_DIR)/benchmark_runner.o | $(BIN_DIR)
	$(CXX) $(CXXFLAGS) $^ -o $@

$(OBJ_DIR)/main.o: $(SRC_DIR)/main.cpp | $(OBJ_DIR)
	$(CXX) $(CXXFLAGS) -c $< -o $@

$(OBJ_DIR)/benchmark_runner.o: $(SRC_DIR)/benchmark_runner.cpp | $(OBJ_DIR)
	$(CXX) $(CXXFLAGS) -c $< -o $@

$(OBJ_DIR)/test_suite.o: $(TEST_DIR)/test_suite.cpp | $(OBJ_DIR)
	$(CXX) $(CXXFLAGS) -c $< -o $@

test: $(TARGET_TEST)
	./$(TARGET_TEST)

benchmark: $(TARGET_BENCH)
	./$(TARGET_BENCH)

clean:
	rm -rf $(OBJ_DIR) $(BIN_DIR)

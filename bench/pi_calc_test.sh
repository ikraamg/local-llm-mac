#!/bin/zsh
# Smoke test: pi fixes a Ruby file with two bugs. Usage: bench/pi_calc_test.sh
dir=$(mktemp -d); cd $dir
cat > calc.rb <<'R'
class Calc
  def average(nums)
    nums.sum / nums.size
  end

  def max(nums)
    nums.sort.first
  end
end
R
cat > calc_test.rb <<'R'
require "minitest/autorun"; require_relative "calc"
class CalcTest < Minitest::Test
  def test_average; assert_equal 2.5, Calc.new.average([2, 3]); end
  def test_max; assert_equal 9, Calc.new.max([3, 9, 1]); end
end
R
start=$(date +%s)
pi --provider gall --model inkling-2-mini -p "calc_test.rb fails. Fix calc.rb so the tests pass. Run ruby calc_test.rb to check." </dev/null > pi.out 2>&1
echo "pi took $(( $(date +%s) - start )) s"
ruby calc_test.rb 2>&1 | tail -1
echo "files: $dir"

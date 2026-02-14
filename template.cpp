/*
 * ========================================
 * 题目：{{PROBLEM_NAME}}
 * 比赛：{{CONTEST_NAME}}
 * 链接：{{URL}}
 * 时间限制：{{TIME_LIMIT}} ms
 * 内存限制：{{MEMORY_LIMIT}} MB
 * ========================================
 */

#include <bits/stdc++.h>
using namespace std;

// ============================================
// 常用宏定义（让代码更简洁）
// ============================================

#define ll long long           // 长整型，防止溢出
#define ull unsigned long long // 无符号长整型
#define pb push_back           // vector 添加元素
#define mp make_pair           // 创建 pair
#define fi first               // pair 的第一个元素
#define se second              // pair 的第二个元素
#define all(x) (x).begin(), (x).end()  // 获取容器的首尾迭代器
#define rep(i, a, b) for(int i = (a); i <= (b); i++)  // 从 a 到 b 循环
#define per(i, a, b) for(int i = (a); i >= (b); i--)  // 从 a 到 b 倒序循环

// ============================================
// 常用常量
// ============================================

const int INF = 0x3f3f3f3f;     // 无穷大（接近 int 最大值）
const ll LINF = 0x3f3f3f3f3f3f3f3f;  // long long 无穷大
const int MOD = 1e9 + 7;        // 常用取模数
const double EPS = 1e-9;        // 浮点数比较精度

// ============================================
// 常用函数
// ============================================

// 快速读入（处理大量数据时比 cin 快）
inline int read() {
    int x = 0, f = 1;
    char ch = getchar();
    while (ch < '0' || ch > '9') {
        if (ch == '-') f = -1;
        ch = getchar();
    }
    while (ch >= '0' && ch <= '9') {
        x = (x << 1) + (x << 3) + (ch ^ 48);
        ch = getchar();
    }
    return x * f;
}

// ============================================
// 主函数
// ============================================

int main() {
    // 加速输入输出（取消 C++ 与 C 的同步）
    // 注意：使用 ios::sync_with_stdio(false) 后不能混用 scanf/printf 和 cin/cout
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    
    // TODO: 在这里写你的代码
    
    return 0;
}

/*
 * ========================================
 * 【算法复杂度分析模板】
 * ========================================
 * 时间复杂度：O(?)
 * 空间复杂度：O(?)
 * 
 * 【解题思路】
 * 1. 
 * 2. 
 * 3. 
 * ========================================
 */

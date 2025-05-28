import 'package:flutter/material.dart';
import 'package:firebase_core/firebase_core.dart';
import 'package:firebase_auth/firebase_auth.dart';
import 'firebase_options.dart';

void main() async {
  WidgetsFlutterBinding.ensureInitialized();
  await Firebase.initializeApp(options: DefaultFirebaseOptions.currentPlatform);
  runApp(const MyApp());
}

class MyApp extends StatelessWidget {
  const MyApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: '주식 예측',
      theme: ThemeData(
        colorScheme: ColorScheme.fromSeed(seedColor: const Color.fromARGB(255, 143, 143, 143)),
        useMaterial3: true,
      ),
      home: StreamBuilder<User?>(
        stream: FirebaseAuth.instance.authStateChanges(),
        builder: (context, snapshot) {
          if (snapshot.connectionState == ConnectionState.waiting) {
            return const Center(child: CircularProgressIndicator());
          }
          if (snapshot.hasData) {
            return HomeScreen(onSettingsChanged: (_) {});
          }
          return const LoginScreen();
        },
      ),
      routes: {
        '/news': (context) => const NewsDetailScreen(),
      },
    );
  }
}

class HomeScreen extends StatefulWidget {
  final ValueChanged<bool> onSettingsChanged;

  const HomeScreen({super.key, required this.onSettingsChanged});

  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  final List<String> recommendedStocks = [
    '삼성전자',
    '카카오',
    '네이버',
    'LG전자',
    'SK하이닉스',
    '현대자동차',
    '현대모비스',
    '셀트리온',
  ];
  Set<String> favoriteStocks = {'한화솔루션', '현대차', '삼성바이오로직스'};
  List<String> recentStocks = [];

  final TextEditingController _searchController = TextEditingController();
  List<String> searchHistory = [];

  @override
  void dispose() {
    _searchController.dispose();
    super.dispose();
  }

  void toggleFavorite(String stock) {
    setState(() {
      if (favoriteStocks.contains(stock)) {
        favoriteStocks.remove(stock);
      } else {
        favoriteStocks.add(stock);
      }
    });
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        backgroundColor: const Color.fromARGB(255, 255, 255, 255),
        title: const Text(
          'HOME',
          style: TextStyle(color: Colors.black),
        ),
      ),
      drawer: Drawer(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.spaceBetween,
          children: [
            Expanded(
              child: ListView(
                padding: EdgeInsets.zero,
                children: [
                  Container(
                    padding: const EdgeInsets.fromLTRB(16, 48, 16, 16),
                    color: const Color.fromARGB(255, 255, 255, 255),
                    alignment: Alignment.centerLeft,
                    child: Row(
                      children: [
                        const CircleAvatar(
                          radius: 24,
                          backgroundColor: Colors.white,
                          child: Icon(Icons.person, color: Color.fromARGB(255, 103, 104, 103)),
                        ),
                        const SizedBox(width: 12),
                        Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: const [
                            Text('사용자 ', style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold)),
                            Text('user@email.com', style: TextStyle(fontSize: 12)),
                          ],
                        ),
                      ],
                    ),
                  ),
                  const Divider(),
                  ExpansionTile(
                    title: const Text(
                      '자주 찾는 종목',
                      style: TextStyle(fontSize: 14, fontWeight: FontWeight.bold),
                    ),
                    children: recommendedStocks.map((stock) => ListTile(
                      title: Text(stock),
                      onTap: () {
                        if (!recentStocks.contains(stock)) {
                          setState(() {
                            recentStocks.add(stock);
                          });
                        }
                        Navigator.pop(context);
                        Navigator.push(
                          context,
                          MaterialPageRoute(
                            builder: (_) => StockDetailScreen(
                              stockName: stock,
                              isFavorite: favoriteStocks.contains(stock),
                              onToggleFavorite: () => toggleFavorite(stock),
                            ),
                          ),
                        );
                      },
                    )).toList(),
                  ),
                  ExpansionTile(
                    title: const Text(
                      '즐겨찾는 종목',
                      style: TextStyle(fontSize: 14, fontWeight: FontWeight.bold),
                    ),
                    children: favoriteStocks.map((stock) => ListTile(
                      leading: IconButton(
                        icon: const Icon(Icons.star, color: Colors.amber),
                        onPressed: () {
                          setState(() {
                            favoriteStocks.remove(stock);
                          });
                        },
                      ),
                      title: Text(stock),
                    )).toList(),
                  ),
                  const Divider(),
                ],
              ),
            ),
            Align(
              alignment: Alignment.bottomRight,
              child: ListTile(
                leading: Icon(Icons.settings, color: Colors.grey),
                title: Text('설정'),
                onTap: () async {
                  final result = await Navigator.push<bool>(
                    context,
                    MaterialPageRoute(
                      builder: (_) => SettingsScreen(initialDarkMode: Theme.of(context).brightness == Brightness.dark),
                    ),
                  );
                  if (result != null) {
                    widget.onSettingsChanged(result);
                  }
                },
              ),
            ),
          ],
        ),
      ),
      body: LayoutBuilder(
        builder: (context, constraints) {
          return SingleChildScrollView(
            child: ConstrainedBox(
              constraints: BoxConstraints(minHeight: constraints.maxHeight),
              child: IntrinsicHeight(
                child: Padding(
                  padding: const EdgeInsets.all(16.0),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Autocomplete<String>(
                        optionsBuilder: (TextEditingValue textEditingValue) {
                          if (textEditingValue.text == '') {
                            return const Iterable<String>.empty();
                          }
                          final query = textEditingValue.text;
                          final allOptions = {...recommendedStocks, ...searchHistory}.toList();
                          final matches = allOptions.where((stock) => stock.contains(query)).toList();

                          matches.sort((a, b) {
                            final aStarts = a.startsWith(query) ? 0 : 1;
                            final bStarts = b.startsWith(query) ? 0 : 1;
                            return aStarts.compareTo(bStarts);
                          });

                          return matches;
                        },
                        onSelected: (String selection) {
                          setState(() {
                            searchHistory.remove(selection);
                            searchHistory.insert(0, selection);
                            if (searchHistory.length > 5) {
                              searchHistory = searchHistory.sublist(0, 5);
                            }
                            if (!recentStocks.contains(selection)) {
                              recentStocks.add(selection);
                            }
                          });

                          _searchController.clear();

                          Navigator.push(
                            context,
                            MaterialPageRoute(
                              builder: (_) => StockDetailScreen(
                                stockName: selection,
                                isFavorite: favoriteStocks.contains(selection),
                                onToggleFavorite: () => toggleFavorite(selection),
                              ),
                            ),
                          );
                        },
                        fieldViewBuilder: (context, fieldTextEditingController, focusNode, onFieldSubmitted) {
                          fieldTextEditingController.text = _searchController.text;
                          return TextField(
                            controller: _searchController,
                            focusNode: focusNode,
                            decoration: InputDecoration(
                              hintText: '종목명을 검색하세요',
                              prefixIcon: const Icon(Icons.search),
                              border: OutlineInputBorder(borderRadius: BorderRadius.circular(12)),
                            ),
                            onSubmitted: (value) {
                              if (recommendedStocks.contains(value)) {
                                setState(() {
                                  searchHistory.remove(value);
                                  searchHistory.insert(0, value);
                                  if (searchHistory.length > 5) {
                                    searchHistory = searchHistory.sublist(0, 5);
                                  }
                                  if (!recentStocks.contains(value)) {
                                    recentStocks.add(value);
                                  }
                                });

                                _searchController.clear();

                                Navigator.push(
                                  context,
                                  MaterialPageRoute(
                                    builder: (_) => StockDetailScreen(
                                      stockName: value,
                                      isFavorite: favoriteStocks.contains(value),
                                      onToggleFavorite: () => toggleFavorite(value),
                                    ),
                                  ),
                                );
                              }
                            },
                          );
                        },
                      ),
                      const SizedBox(height: 12),
                      const SizedBox(height: 24),
                      Container(
                        padding: const EdgeInsets.all(12),
                        margin: const EdgeInsets.symmetric(vertical: 12),
                        decoration: BoxDecoration(
                          color: Colors.grey.shade100,
                          borderRadius: BorderRadius.circular(12),
                        ),
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            const Text(
                              '오늘의 추천 종목',
                              style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold),
                            ),
                            const SizedBox(height: 8),
                            ListTile(title: Text('현대모비스'), trailing: Icon(Icons.arrow_forward_ios, size: 16)),
                            ListTile(title: Text('삼성전자'), trailing: Icon(Icons.arrow_forward_ios, size: 16)),
                          ]
                        ),
                      ),
                      Container(
                        padding: const EdgeInsets.all(12),
                        margin: const EdgeInsets.symmetric(vertical: 12),
                        decoration: BoxDecoration(
                          color: const Color.fromARGB(255, 245, 245, 245),
                          borderRadius: BorderRadius.circular(12),
                        ),
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            const Text(
                              '최근 본 종목',
                              style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold),
                            ),
                            const SizedBox(height: 8),
                            ...recentStocks.map((stock) => ListTile(
                                  title: Text(stock),
                                  trailing: Icon(Icons.history),
                                )),
                          ],
                        ),
                      ),
                      SizedBox(height: 1000),
                    ],
                  ),
                ),
              ),
            ),
          );
        },
      ),
    );
  }
}

class StockDetailScreen extends StatefulWidget {
  final String stockName;
  final bool isFavorite;
  final VoidCallback onToggleFavorite;

  const StockDetailScreen({
    super.key,
    required this.stockName,
    required this.isFavorite,
    required this.onToggleFavorite,
  });

  @override
  State<StockDetailScreen> createState() => _StockDetailScreenState();
}

class _StockDetailScreenState extends State<StockDetailScreen> {
  late bool _isFavorite;

  @override
  void initState() {
    super.initState();
    _isFavorite = widget.isFavorite;
  }

  void _toggleFavorite() {
    setState(() {
      _isFavorite = !_isFavorite;
    });
    widget.onToggleFavorite();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text('${widget.stockName} 상세'),
        actions: [
          IconButton(
            icon: AnimatedSwitcher(
              duration: const Duration(milliseconds: 300),
              transitionBuilder: (child, animation) =>
                  FadeTransition(opacity: animation, child: child),
              child: Icon(
                _isFavorite ? Icons.star : Icons.star_border,
                key: ValueKey(_isFavorite),
                color: Colors.amber,
              ),
            ),
            onPressed: _toggleFavorite,
          ),
        ],
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              widget.stockName,
              style: const TextStyle(fontSize: 24, fontWeight: FontWeight.bold),
            ),
            const SizedBox(height: 12),
            Row(
              children: const [
                Icon(Icons.trending_up, color: Colors.green),
                SizedBox(width: 8),
                Text(
                  '상승 확률: 83%',
                  style: TextStyle(fontSize: 18),
                ),
              ],
            ),
            const SizedBox(height: 8),
            const Text(
              '최근 뉴스, 기술적 지표 등을 종합적으로 분석한 결과 상승 가능성이 높습니다.',
              style: TextStyle(fontSize: 14),
            ),
            const SizedBox(height: 24),
            const Text(
              '예측 차트 (준비 중)',
              style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold),
            ),
            Container(
              margin: const EdgeInsets.only(top: 8),
              height: 150,
              color: Colors.grey,
              child: const Center(child: Text('차트 영역')),
            ),
            const SizedBox(height: 32),
            const Text(
              '관련 뉴스',
              style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold),
            ),
            const SizedBox(height: 8),
            Column(
              children: List.generate(3, (index) {
                return Column(
                  children: [
                    ListTile(
                      title: Text('삼성전자 관련 뉴스 ${index + 1}'),
                      subtitle: Text('2025-05-${7 - index}'),
                      trailing: const Icon(Icons.arrow_forward_ios, size: 16),
                      onTap: () => Navigator.pushNamed(context, '/news'),
                    ),
                    const Divider(),
                  ],
                );
              }),
            ),
            const SizedBox(height: 8),
            Align(
              alignment: Alignment.centerRight,
              child: TextButton(
                style: TextButton.styleFrom(
                  padding: const EdgeInsets.symmetric(horizontal: 12),
                  minimumSize: const Size(0, 30),
                  tapTargetSize: MaterialTapTargetSize.shrinkWrap,
                  visualDensity: VisualDensity.compact,
                ),
                onPressed: () {
                  Navigator.pushNamed(context, '/news');
                },
                child: const Text('전체 보기', style: TextStyle(fontSize: 12)),
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class NewsDetailScreen extends StatelessWidget {
  const NewsDetailScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('뉴스 상세')),
      body: const Center(
        child: Text('뉴스 상세 화면'),
      ),
    );
  }
}

class LoginScreen extends StatefulWidget {
  const LoginScreen({super.key});

  @override
  State<LoginScreen> createState() => _LoginScreenState();
}

class _LoginScreenState extends State<LoginScreen> {
  final TextEditingController emailController = TextEditingController();
  final TextEditingController passwordController = TextEditingController();
  final FocusNode emailFocus = FocusNode();
  final FocusNode passwordFocus = FocusNode();

  Future<void> _login() async {
    final email = emailController.text;
    final password = passwordController.text;

    if (email.isEmpty || password.isEmpty) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('이메일과 비밀번호를 모두 입력하세요')),
      );
      return;
    }

    try {
      await FirebaseAuth.instance.signInWithEmailAndPassword(
        email: email,
        password: password,
      );
      Navigator.pushReplacementNamed(context, '/home');
    } catch (e) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('로그인 실패: $e')),
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Log in'),
        backgroundColor: Colors.redAccent,
      ),
      body: GestureDetector(
        onTap: () {
          FocusScope.of(context).unfocus(); // 키보드 닫기
        },
        child: SingleChildScrollView(
          padding: const EdgeInsets.all(24),
          child: Column(
            children: [
              const SizedBox(height: 60),
              TextField(
                controller: emailController,
                focusNode: emailFocus,
                decoration: const InputDecoration(
                  labelText: 'Enter email',
                  border: UnderlineInputBorder(),
                ),
                keyboardType: TextInputType.emailAddress,
              ),
              const SizedBox(height: 20),
              TextField(
                controller: passwordController,
                focusNode: passwordFocus,
                decoration: const InputDecoration(
                  labelText: 'Enter password',
                  border: UnderlineInputBorder(),
                ),
                obscureText: true,
              ),
              const SizedBox(height: 30),
              ElevatedButton(
                onPressed: _login,
                style: ElevatedButton.styleFrom(
                  backgroundColor: const Color.fromARGB(255, 230, 210, 184),
                  shape: const CircleBorder(),
                  padding: const EdgeInsets.all(16),
                ),
                child: const Icon(Icons.arrow_forward),
              ),
              // 회원가입 버튼 추가
              TextButton(
                onPressed: () {
                  Navigator.push(
                    context,
                    MaterialPageRoute(builder: (_) => const SignUpScreen()),
                  );
                },
                child: const Text("계정이 없으신가요? 회원가입"),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

// 회원가입 화면
class SignUpScreen extends StatelessWidget {
  const SignUpScreen({super.key});

  @override
  Widget build(BuildContext context) {
    final TextEditingController emailController = TextEditingController();
    final TextEditingController passwordController = TextEditingController();

    return Scaffold(
      appBar: AppBar(
        title: const Text('Sign up'),
        backgroundColor: const Color.fromARGB(255, 180, 209, 242),
      ),
      body: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          children: [
            const SizedBox(height: 40),
            TextField(
              controller: emailController,
              decoration: const InputDecoration(
                labelText: 'Email',
                border: UnderlineInputBorder(),
              ),
              keyboardType: TextInputType.emailAddress,
            ),
            const SizedBox(height: 20),
            TextField(
              controller: passwordController,
              decoration: const InputDecoration(
                labelText: 'Password',
                border: UnderlineInputBorder(),
              ),
              obscureText: true,
            ),
            const SizedBox(height: 30),
            ElevatedButton(
              onPressed: () async {
                final email = emailController.text;
                final password = passwordController.text;

                try {
                  await FirebaseAuth.instance.createUserWithEmailAndPassword(
                    email: email,
                    password: password,
                  );
                  ScaffoldMessenger.of(context).showSnackBar(
                    const SnackBar(content: Text('회원가입 성공')),
                  );
                  Navigator.pop(context);
                } catch (e) {
                  ScaffoldMessenger.of(context).showSnackBar(
                    SnackBar(content: Text('회원가입 실패: $e')),
                  );
                }
              },
              style: ElevatedButton.styleFrom(
                backgroundColor: Colors.orangeAccent,
                padding: const EdgeInsets.symmetric(horizontal: 32, vertical: 12),
              ),
              child: const Text('회원가입'),
            ),
          ],
        ),
      ),
    );
  }
}
class SettingsScreen extends StatefulWidget {
  final bool initialDarkMode;
  const SettingsScreen({super.key, required this.initialDarkMode});

  @override
  State<SettingsScreen> createState() => _SettingsScreenState();
}

class _SettingsScreenState extends State<SettingsScreen> {
  bool isDark = false;

  @override
  void initState() {
    super.initState();
    isDark = widget.initialDarkMode;
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('설정')),
      body: ListView(
        children: [
          SwitchListTile(
            secondary: Icon(Icons.dark_mode),
            title: Text('다크 모드'),
            value: isDark,
            onChanged: (value) {
              setState(() {
                isDark = value;
              });
              Navigator.pop(context, isDark);
            },
          ),
          Divider(),
          ListTile(
            leading: Icon(Icons.login),
            title: Text('로그인 / 로그아웃'),
            subtitle: Text('계정 연결 또는 로그아웃'),
            onTap: () {
              // TODO: 로그인/로그아웃 처리
            },
          ),
          Divider(),
          SwitchListTile(
            secondary: Icon(Icons.notifications_active),
            title: Text('푸시 알림'),
            value: true,
            onChanged: (value) {
              // TODO: 알림 on/off 처리
            },
          ),
        ],
      ),
    );
  }
}

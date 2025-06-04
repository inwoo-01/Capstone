import 'screens/signup_screen.dart';
import 'screens/id_password_recovery_screen.dart';
import 'screens/settings_screen.dart';
import 'package:flutter/material.dart';

class ThemeModeNotifier extends ValueNotifier<ThemeMode> {
  ThemeModeNotifier() : super(ThemeMode.system);

  void toggle(bool isDarkMode) {
    value = isDarkMode ? ThemeMode.dark : ThemeMode.light;
  }
}

void main() {
  final themeModeNotifier = ThemeModeNotifier();
  runApp(ValueListenableBuilder<ThemeMode>(
    valueListenable: themeModeNotifier,
    builder: (context, mode, _) {
      return MyApp(themeMode: mode, onToggleTheme: themeModeNotifier.toggle);
    },
  ));
} 

class MyApp extends StatelessWidget {
  final ThemeMode themeMode;
  final ValueChanged<bool> onToggleTheme;

  const MyApp({super.key, required this.themeMode, required this.onToggleTheme});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: '주식 예측',
      theme: ThemeData(
        brightness: Brightness.light,
        colorScheme: ColorScheme.fromSeed(
          seedColor: Colors.blueGrey,
          brightness: Brightness.light,
        ),
        scaffoldBackgroundColor: Colors.white,
        appBarTheme: const AppBarTheme(
          backgroundColor: Colors.white,
          foregroundColor: Colors.black,
          iconTheme: IconThemeData(color: Colors.black),
        ),
        textTheme: const TextTheme(
          bodyMedium: TextStyle(color: Colors.black87),
          titleMedium: TextStyle(color: Colors.black),
          headlineMedium: TextStyle(color: Colors.black, fontWeight: FontWeight.bold),
        ),
        cardColor: Color(0xFFF5F5F5),
        useMaterial3: true,
      ),
      darkTheme: ThemeData(
        brightness: Brightness.dark,
        colorScheme: ColorScheme.fromSeed(
          seedColor: Colors.blueGrey,
          brightness: Brightness.dark,
        ),
        scaffoldBackgroundColor: Color(0xFF121212),
        appBarTheme: const AppBarTheme(
          backgroundColor: Color(0xFF1F1F1F),
          foregroundColor: Colors.white,
          iconTheme: IconThemeData(color: Colors.white),
        ),
        textTheme: const TextTheme(
          bodyMedium: TextStyle(color: Colors.white70),
          titleMedium: TextStyle(color: Colors.white),
          headlineMedium: TextStyle(color: Colors.white, fontWeight: FontWeight.bold),
        ),
        cardColor: Color(0xFF1E1E1E),
        useMaterial3: true,
      ),
      themeMode: themeMode,
      home: LoginScreen(onToggleTheme: onToggleTheme),
      routes: {
        '/news': (context) => const NewsDetailScreen(),
      },
    );
  }
}

class HomeScreen extends StatefulWidget {
  final ValueChanged<bool> onSettingsChanged;
  final ValueChanged<bool> onToggleTheme;

  const HomeScreen({super.key, required this.onSettingsChanged, required this.onToggleTheme});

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
        iconTheme: IconThemeData(
          color: Theme.of(context).brightness == Brightness.dark ? Colors.white : Colors.black,
        ),
        backgroundColor: Theme.of(context).brightness == Brightness.dark
            ? Theme.of(context).appBarTheme.backgroundColor
            : const Color.fromARGB(255, 255, 255, 255),
        title: Text(
          'HOME',
          style: TextStyle(
            color: Theme.of(context).brightness == Brightness.dark ? Colors.white : Colors.black,
          ),
        ),
      ),
      drawer: Drawer(
        child: Container(
          color: Theme.of(context).scaffoldBackgroundColor,
          child: Column(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              Expanded(
                child: ListView(
                  padding: EdgeInsets.zero,
                  children: [
                    Container(
                      padding: const EdgeInsets.fromLTRB(16, 48, 16, 16),
                      color: Theme.of(context).brightness == Brightness.dark
                          ? Colors.grey[900]
                          : const Color.fromARGB(255, 255, 255, 255),
                      alignment: Alignment.centerLeft,
                      child: Row(
                        children: [
                          CircleAvatar(
                            radius: 24,
                            backgroundColor: Theme.of(context).brightness == Brightness.dark
                                ? Colors.grey[800]
                                : Colors.white,
                            child: Icon(
                              Icons.person,
                              color: Theme.of(context).brightness == Brightness.dark
                                  ? Colors.white
                                  : Color.fromARGB(255, 103, 104, 103),
                            ),
                          ),
                          const SizedBox(width: 12),
                          Column(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              Text(
                                '사용자 ',
                                style: TextStyle(
                                  fontSize: 16,
                                  fontWeight: FontWeight.bold,
                                  color: Theme.of(context).brightness == Brightness.dark
                                      ? Colors.white
                                      : Colors.black,
                                ),
                              ),
                              Text(
                                'user@email.com',
                                style: TextStyle(
                                  fontSize: 12,
                                  color: Theme.of(context).brightness == Brightness.dark
                                      ? Colors.white70
                                      : Colors.black54,
                                ),
                              ),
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
                        builder: (_) => SettingsScreen(onToggleTheme: widget.onToggleTheme),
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
                          color: Theme.of(context).cardColor,
                          borderRadius: BorderRadius.circular(12),
                        ),
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(
                              '오늘의 추천 종목',
                              style: Theme.of(context).textTheme.titleMedium,
                            ),
                            const SizedBox(height: 8),
                            ListTile(
                              title: Text(
                                '현대모비스',
                                style: Theme.of(context).textTheme.bodyMedium,
                              ),
                              trailing: Icon(Icons.arrow_forward_ios, size: 16),
                            ),
                            ListTile(
                              title: Text(
                                '삼성전자',
                                style: Theme.of(context).textTheme.bodyMedium,
                              ),
                              trailing: Icon(Icons.arrow_forward_ios, size: 16),
                            ),
                          ]
                        ),
                      ),
                      Container(
                        padding: const EdgeInsets.all(12),
                        margin: const EdgeInsets.symmetric(vertical: 12),
                        decoration: BoxDecoration(
                          color: Theme.of(context).cardColor,
                          borderRadius: BorderRadius.circular(12),
                        ),
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(
                              '최근 본 종목',
                              style: Theme.of(context).textTheme.titleMedium,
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


class LoginScreen extends StatelessWidget {
  final ValueChanged<bool> onToggleTheme;
  const LoginScreen({super.key, required this.onToggleTheme});

  @override
  Widget build(BuildContext context) {
    final formKey = GlobalKey<FormState>();
    final TextEditingController emailController = TextEditingController();
    final TextEditingController passwordController = TextEditingController();
    final isDarkMode = Theme.of(context).brightness == Brightness.dark;

    return Scaffold(
      backgroundColor: Theme.of(context).scaffoldBackgroundColor,
      body: SafeArea(
        child: Align(
          alignment: Alignment.topCenter,
          child: SingleChildScrollView(
            padding: const EdgeInsets.fromLTRB(24, 94, 24, 50),
            child: Form(
              key: formKey,
              child: Column(
                mainAxisAlignment: MainAxisAlignment.start,
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  Text(
                    '주식 예측 앱',
                    style: Theme.of(context).textTheme.headlineMedium?.copyWith(
                          fontWeight: FontWeight.bold,
                        ),
                    textAlign: TextAlign.center,
                  ),
                  const SizedBox(height: 48),
                  TextFormField(
                    controller: emailController,
                    autovalidateMode: AutovalidateMode.onUserInteraction,
                    decoration: InputDecoration(
                      labelText: 'E-mail',
                      prefixIcon: const Icon(Icons.email),
                      border: OutlineInputBorder(borderRadius: BorderRadius.circular(12)),
                      filled: true,
                      errorStyle: TextStyle(
                        color: Colors.red[700],
                        fontWeight: FontWeight.bold,
                        fontSize: 13,
                      ),
                      contentPadding: const EdgeInsets.symmetric(vertical: 18, horizontal: 16),
                    ),
                    validator: (value) {
                      if (value == null || value.isEmpty) {
                        return '이메일을 입력하세요';
                      }
                      if (!RegExp(r'^[^@]+@[^@]+\.[^@]+').hasMatch(value)) {
                        return '올바른 이메일 형식이 아닙니다';
                      }
                      return null;
                    },
                  ),
                  const SizedBox(height: 16),
                  TextFormField(
                    controller: passwordController,
                    autovalidateMode: AutovalidateMode.onUserInteraction,
                    decoration: InputDecoration(
                      labelText: 'Password',
                      prefixIcon: const Icon(Icons.lock),
                      border: OutlineInputBorder(borderRadius: BorderRadius.circular(12)),
                      filled: true,
                      errorStyle: TextStyle(
                        color: Colors.red[700],
                        fontWeight: FontWeight.bold,
                        fontSize: 13,
                      ),
                      contentPadding: const EdgeInsets.symmetric(vertical: 18, horizontal: 16),
                    ),
                    obscureText: true,
                    validator: (value) {
                      if (value == null || value.isEmpty) {
                        return '비밀번호를 입력하세요';
                      }
                      return null;
                    },
                  ),
                  const SizedBox(height: 24),
                  ElevatedButton(
                    style: ElevatedButton.styleFrom(
                      padding: const EdgeInsets.symmetric(vertical: 16),
                      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
                    ),
                    onPressed: () {
                      if (formKey.currentState?.validate() ?? false) {
                        Navigator.pushReplacement(
                          context,
                          MaterialPageRoute(
                            builder: (_) => HomeScreen(onSettingsChanged: (_) {}, onToggleTheme: onToggleTheme),
                          ),
                        );
                      } else {
                        ScaffoldMessenger.of(context).showSnackBar(
                          SnackBar(content: Text('입력한 정보를 확인해주세요')),
                        );
                      }
                    },
                    child: const Text('로그인', style: TextStyle(fontSize: 16)),
                  ),
                  const SizedBox(height: 20),
                  Row(
                    mainAxisAlignment: MainAxisAlignment.center,
                    children: [
                      TextButton(
                        onPressed: () {
                          Navigator.push(
                            context,
                            MaterialPageRoute(builder: (_) => const SignupScreen()),
                          );
                        },
                        child: const Text('회원가입'),
                      ),
                      const Text(' / '),
                      TextButton(
                        onPressed: () {
                          Navigator.push(
                            context,
                            MaterialPageRoute(builder: (_) => const IdPasswordRecoveryScreen()),
                          );
                        },
                        child: const Text('비밀번호 찾기'),
                      ),
                    ],
                  ),
                  const SizedBox(height: 24),
                ],
              ),
            ),
          ),
        ),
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
  final bool isStockRising = true; // true면 상승, false면 하락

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
              children: [
                Icon(
                  isStockRising ? Icons.trending_up : Icons.trending_down,
                  color: isStockRising ? Colors.green : Colors.red,
                ),
                const SizedBox(width: 8),
                Text(
                  isStockRising ? '상승 예상' : '하락 예상',
                  style: const TextStyle(fontSize: 18),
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


class SettingsScreen extends StatelessWidget {
  final ValueChanged<bool> onToggleTheme;
  const SettingsScreen({super.key, required this.onToggleTheme});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('설정')),
      body: ListView(
        children: [
          // 프로필 수정 섹션
          ListTile(
            leading: const Icon(Icons.person),
            title: const Text('프로필 수정'),
            onTap: () {
              Navigator.push(
                context,
                MaterialPageRoute(builder: (_) => const EditProfileScreen()),
              );
            },
          ),
          const Divider(),
          SwitchListTile(
            title: const Text('다크 모드'),
            value: Theme.of(context).brightness == Brightness.dark,
            onChanged: (bool value) {
              onToggleTheme(value);
            },
          ),
          const Divider(),
          ListTile(
            leading: const Icon(Icons.info_outline),
            title: const Text('앱 정보'),
            onTap: () {
              showAboutDialog(
                context: context,
                applicationName: '주식 예측 앱',
                applicationVersion: '1.0.0',
                applicationLegalese: '© 2025 Capstone Team',
              );
            },
          ),
          ListTile(
            leading: const Icon(Icons.logout),
            title: const Text('로그아웃'),
            onTap: () {
              Navigator.pushAndRemoveUntil(
                context,
                MaterialPageRoute(
                  builder: (_) => LoginScreen(onToggleTheme: onToggleTheme),
                ),
                (Route<dynamic> route) => false,
              );
            },
          ),
        ],
      ),
    );
  }
}


class EditProfileScreen extends StatelessWidget {
  const EditProfileScreen({super.key});

  @override
  Widget build(BuildContext context) {
    final TextEditingController nameController = TextEditingController(text: '사용자');
    final TextEditingController emailController = TextEditingController(text: 'user@email.com');

    return Scaffold(
      appBar: AppBar(title: const Text('프로필 수정')),
      body: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          children: [
            CircleAvatar(
              radius: 40,
              backgroundColor: Colors.grey[300],
              child: const Icon(Icons.person, size: 40, color: Colors.white),
            ),
            const SizedBox(height: 24),
            TextFormField(
              controller: nameController,
              decoration: InputDecoration(
                labelText: '이름',
                border: OutlineInputBorder(borderRadius: BorderRadius.circular(12)),
              ),
            ),
            const SizedBox(height: 16),
            TextFormField(
              controller: emailController,
              decoration: InputDecoration(
                labelText: '이메일',
                border: OutlineInputBorder(borderRadius: BorderRadius.circular(12)),
              ),
            ),
            const SizedBox(height: 24),
            ElevatedButton(
              onPressed: () {
                Navigator.pop(context);
              },
              child: const Text('저장'),
            ),
          ],
        ),
      ),
    );
  }
}

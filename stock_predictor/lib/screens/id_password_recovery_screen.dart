import 'package:flutter/material.dart';

class IdPasswordRecoveryScreen extends StatelessWidget {
  const IdPasswordRecoveryScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('비밀번호 찾기')),
      body: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          children: const [
            TextField(
              decoration: InputDecoration(labelText: '이메일'),
            ),
            SizedBox(height: 20),
            ElevatedButton(
              onPressed: null, // TODO: 비밀번호 복구 로직 추가
              child: Text('비밀번호 재설정 링크 전송'),
            ),
          ],
        ),
      ),
    );
  }
}
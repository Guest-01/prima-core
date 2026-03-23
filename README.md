# prima-core

OMR(Optical Music Recognition) API server powered by [HOMR](https://github.com/liebharc/homr).

악보 이미지를 MusicXML로 변환하는 API 서버입니다.

## API

### Health Check

```
GET /health
```

### OMR 처리

```
POST /api/v1/omr/process
Content-Type: multipart/form-data
```

| 파라미터 | 타입 | 설명 |
|---|---|---|
| `file` | file | 악보 이미지 (.jpg, .jpeg, .png) |

**응답**: MusicXML (`application/vnd.recordare.musicxml+xml`)

## 실행

### Docker

```bash
make build
make run
```

### Docker Compose (개발)

```bash
make dev-up    # 시작
make dev-logs  # 로그
make dev-down  # 종료
```

서버는 `http://localhost:8000` 에서 실행됩니다.

## 환경변수

| 변수 | 기본값 | 설명 |
|---|---|---|
| `MAX_CONCURRENT` | CPU 코어 수 | 동시 OMR 처리 수 |

## License

[AGPL-3.0](LICENSE)

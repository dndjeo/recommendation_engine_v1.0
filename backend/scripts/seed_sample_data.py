"""
모두의한국어 서비스 샘플 데이터 생성 스크립트

사용법:
    python scripts/seed_sample_data.py

또는 API를 직접 호출하려면:
    1. 서비스 ID 확인: GET http://localhost:8000/api/v1/services
    2. 이 스크립트의 SERVICE_ID를 해당 ID로 변경
    3. 스크립트 실행
"""

import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import requests
import random

# ============================================
# 설정
# ============================================
BASE_URL = "http://localhost:8000/api/v1"
SERVICE_CODE = "edu01"  # 모두의한국어 서비스 코드

# ============================================
# 1. 서비스 ID 조회
# ============================================
def get_service_id():
    """서비스 코드로 서비스 ID 조회"""
    response = requests.get(f"{BASE_URL}/services")
    response.raise_for_status()

    services = response.json()["items"]
    for service in services:
        if service["code"] == SERVICE_CODE:
            print(f"✓ 서비스 찾음: {service['name']} (ID: {service['id']})")
            return service["id"]

    raise ValueError(f"서비스 코드 '{SERVICE_CODE}'를 찾을 수 없습니다.")

# ============================================
# 2. 아이템 데이터 생성 (100개)
# ============================================
def generate_items():
    """100개의 아이템 데이터 생성"""
    items = []

    categories = [
        ("초급문법", "초급", "문법"),
        ("중급문법", "중급", "문법"),
        ("고급문법", "고급", "문법"),
        ("어휘", "초급", "어휘"),
        ("어휘", "중급", "어휘"),
        ("어휘", "고급", "어휘"),
        ("듣기", "초급", "듣기"),
        ("듣기", "중급", "듣기"),
        ("듣기", "고급", "듣기"),
        ("읽기", "초급", "읽기"),
        ("읽기", "중급", "읽기"),
        ("읽기", "고급", "읽기"),
        ("말하기", "초급", "말하기"),
        ("말하기", "중급", "말하기"),
        ("말하기", "고급", "말하기"),
    ]

    content_names = {
        "문법": ["기본 문형", "연결 어미", "종결 어미", "조사 활용", "시제 표현", "높임말", "피동 표현", "사동 표현"],
        "어휘": ["일상 어휘", "음식 어휘", "여행 어휘", "직장 어휘", "감정 표현", "관용 표현", "속담", "사자성어"],
        "듣기": ["일상 대화", "뉴스 듣기", "강연 듣기", "드라마 대사", "인터뷰 듣기", "발음 연습", "받아쓰기", "요약하기"],
        "읽기": ["동화 읽기", "에세이 읽기", "뉴스 기사", "소설 읽기", "시 읽기", "논문 읽기", "광고문 분석", "계약서 읽기"],
        "말하기": ["발음 연습", "롤플레이", "토론하기", "발표하기", "인터뷰", "일상 회화", "전화 통화", "프레젠테이션"],
    }

    item_id = 1
    for category, level, content_type in categories:
        names = content_names[content_type]
        for i in range(min(7, 100 - len(items))):  # 각 카테고리에서 최대 7개
            if len(items) >= 100:
                break
            name = f"{names[i % len(names)]} {item_id}"
            items.append({
                "external_id": f"item_{item_id:03d}",
                "name": name,
                "category": category,
                "metadata": {
                    "level": level,
                    "duration": random.randint(15, 60),
                    "type": content_type
                }
            })
            item_id += 1

    # 100개가 안 되면 추가
    while len(items) < 100:
        cat_info = random.choice(categories)
        category, level, content_type = cat_info
        names = content_names[content_type]
        name = f"{random.choice(names)} {item_id}"
        items.append({
            "external_id": f"item_{item_id:03d}",
            "name": name,
            "category": category,
            "metadata": {
                "level": level,
                "duration": random.randint(15, 60),
                "type": content_type
            }
        })
        item_id += 1

    return items[:100]

# ============================================
# 3. 사용자 데이터 생성 (100개)
# ============================================
def generate_users():
    """100개의 사용자 데이터 생성"""
    users = []

    countries = ["일본", "중국", "미국", "베트남", "태국", "프랑스", "독일", "영국", "캐나다", "호주",
                 "인도네시아", "필리핀", "러시아", "브라질", "인도", "스페인", "이탈리아", "멕시코", "말레이시아", "싱가포르"]
    levels = ["초급", "중급", "고급"]
    age_groups = ["10대", "20대", "30대", "40대", "50대"]

    for i in range(1, 101):
        users.append({
            "external_id": f"user_{i:03d}",
            "metadata": {
                "country": random.choice(countries),
                "level": random.choice(levels),
                "age_group": random.choice(age_groups)
            }
        })

    return users

# ============================================
# 4. 상호작용 생성 함수 (300개)
# ============================================
def generate_interactions(users, items):
    """
    300개의 상호작용 데이터 생성
    사용자 레벨에 맞는 콘텐츠 위주로 상호작용 생성
    """
    interactions = []

    # 레벨별 아이템 분류
    level_items = {"초급": [], "중급": [], "고급": []}
    for item in items:
        level = item["metadata"]["level"]
        level_items[level].append(item["external_id"])

    # 각 사용자당 약 3개의 상호작용 생성 (300개 목표)
    interaction_count = 0
    max_interactions = 300

    while interaction_count < max_interactions:
        user = random.choice(users)
        user_level = user["metadata"]["level"]
        user_id = user["external_id"]

        # 70% 확률로 자기 레벨, 30% 확률로 다른 레벨 콘텐츠
        if random.random() < 0.7:
            item_pool = level_items[user_level]
            rating_range = [4.0, 4.5, 5.0]
        else:
            other_levels = [l for l in ["초급", "중급", "고급"] if l != user_level]
            item_pool = level_items[random.choice(other_levels)]
            rating_range = [2.5, 3.0, 3.5, 4.0]

        if not item_pool:
            continue

        item_id = random.choice(item_pool)

        # 상호작용 타입 선택
        interaction_type = random.choice(["view", "complete", "rating"])

        if interaction_type == "view":
            interactions.append({
                "user_external_id": user_id,
                "item_external_id": item_id,
                "interaction_type": "view",
                "value": 1.0,
                "metadata": {"progress": random.randint(10, 50)}
            })
        elif interaction_type == "complete":
            interactions.append({
                "user_external_id": user_id,
                "item_external_id": item_id,
                "interaction_type": "complete",
                "value": 1.0,
                "metadata": {"progress": 100}
            })
        else:  # rating
            interactions.append({
                "user_external_id": user_id,
                "item_external_id": item_id,
                "interaction_type": "rating",
                "value": random.choice(rating_range),
                "metadata": {}
            })

        interaction_count += 1

    return interactions

# ============================================
# 5. 데이터 생성 실행
# ============================================
def create_items(service_id, items):
    """아이템 벌크 생성"""
    print("\n📚 아이템 생성 중...")

    response = requests.post(
        f"{BASE_URL}/services/{service_id}/items/bulk",
        json={"items": items}
    )

    if response.status_code == 201:
        result = response.json()
        print(f"   ✓ 생성: {result['created']}/{result['total']}")
        if result['errors']:
            print(f"   ⚠ 에러: {result['errors'][:3]}...")
    else:
        print(f"   ✗ 실패: {response.status_code} - {response.text}")

def create_users(service_id, users):
    """사용자 벌크 생성"""
    print("\n👥 사용자 생성 중...")

    response = requests.post(
        f"{BASE_URL}/services/{service_id}/users/bulk",
        json={"users": users}
    )

    if response.status_code == 201:
        result = response.json()
        print(f"   ✓ 생성: {result['created']}/{result['total']}")
        if result['errors']:
            print(f"   ⚠ 에러: {result['errors'][:3]}...")
    else:
        print(f"   ✗ 실패: {response.status_code} - {response.text}")

def create_interactions(service_id, interactions):
    """상호작용 벌크 생성"""
    print("\n🔗 상호작용 생성 중...")
    print(f"   총 {len(interactions)}개 상호작용 준비됨")

    response = requests.post(
        f"{BASE_URL}/services/{service_id}/interactions/bulk",
        json={"interactions": interactions}
    )

    if response.status_code == 201:
        result = response.json()
        print(f"   ✓ 생성: {result['created']}/{result['total']}")
        if result['errors']:
            print(f"   ⚠ 에러 ({len(result['errors'])}개): {result['errors'][:3]}...")
    else:
        print(f"   ✗ 실패: {response.status_code} - {response.text}")

def delete_existing_data(service_id):
    """기존 데이터 삭제"""
    print("\n🗑️ 기존 데이터 삭제 중...")

    # 상호작용 삭제
    response = requests.delete(f"{BASE_URL}/services/{service_id}/interactions")
    if response.status_code in [200, 204]:
        print("   ✓ 상호작용 삭제 완료")
    elif response.status_code == 404:
        print("   - 삭제할 상호작용 없음")
    else:
        print(f"   ⚠ 상호작용 삭제: {response.status_code}")

    # 사용자 삭제
    response = requests.delete(f"{BASE_URL}/services/{service_id}/users")
    if response.status_code in [200, 204]:
        print("   ✓ 사용자 삭제 완료")
    elif response.status_code == 404:
        print("   - 삭제할 사용자 없음")
    else:
        print(f"   ⚠ 사용자 삭제: {response.status_code}")

    # 아이템 삭제
    response = requests.delete(f"{BASE_URL}/services/{service_id}/items")
    if response.status_code in [200, 204]:
        print("   ✓ 아이템 삭제 완료")
    elif response.status_code == 404:
        print("   - 삭제할 아이템 없음")
    else:
        print(f"   ⚠ 아이템 삭제: {response.status_code}")

def start_training(service_id):
    """모델 학습 시작"""
    print("\n🤖 모델 학습 시작...")

    # 사용 가능한 알고리즘 확인
    algo_response = requests.get(f"{BASE_URL}/algorithms")
    if algo_response.status_code == 200:
        algorithms = algo_response.json()["algorithms"]
        print(f"   사용 가능한 알고리즘: {[a['name'] for a in algorithms]}")

        if algorithms:
            algo_name = algorithms[0]["name"]

            # 학습 작업 생성
            response = requests.post(
                f"{BASE_URL}/training/jobs",
                json={
                    "service_id": service_id,
                    "algorithm": algo_name,
                    "parameters": {}
                }
            )

            if response.status_code == 201:
                job = response.json()
                print(f"   ✓ 학습 작업 생성: {job['id']}")
                print(f"   ✓ 상태: {job['status']}")
                print(f"\n   📊 학습 상태 확인:")
                print(f"      GET {BASE_URL}/training/jobs/{job['id']}")
            else:
                print(f"   ✗ 실패: {response.status_code} - {response.text}")
    else:
        print(f"   ✗ 알고리즘 조회 실패: {algo_response.status_code}")

def show_summary(service_id):
    """데이터 요약 표시"""
    print("\n" + "="*50)
    print("📊 데이터 요약")
    print("="*50)

    # 아이템 수
    items_resp = requests.get(f"{BASE_URL}/services/{service_id}/items?size=1")
    if items_resp.status_code == 200:
        print(f"   아이템: {items_resp.json()['total']}개")

    # 사용자 수
    users_resp = requests.get(f"{BASE_URL}/services/{service_id}/users?size=1")
    if users_resp.status_code == 200:
        print(f"   사용자: {users_resp.json()['total']}명")

    # 상호작용 수
    interactions_resp = requests.get(f"{BASE_URL}/services/{service_id}/interactions?size=1")
    if interactions_resp.status_code == 200:
        print(f"   상호작용: {interactions_resp.json()['total']}건")

    # 학습 작업
    jobs_resp = requests.get(f"{BASE_URL}/training/jobs?service_id={service_id}")
    if jobs_resp.status_code == 200:
        jobs = jobs_resp.json()["items"]
        if jobs:
            print(f"   학습 작업: {len(jobs)}개")
            for job in jobs[:3]:
                print(f"      - {job['algorithm']}: {job['status']}")

# ============================================
# 메인 실행
# ============================================
if __name__ == "__main__":
    print("="*50)
    print("🇰🇷 모두의한국어 샘플 데이터 생성")
    print("="*50)

    try:
        # 1. 서비스 ID 조회
        service_id = get_service_id()

        # 2. 기존 데이터 삭제
        delete_existing_data(service_id)

        # 3. 데이터 생성
        items = generate_items()
        users = generate_users()
        interactions = generate_interactions(users, items)

        print(f"\n📋 생성할 데이터:")
        print(f"   아이템: {len(items)}개")
        print(f"   사용자: {len(users)}명")
        print(f"   상호작용: {len(interactions)}건")

        # 4. 아이템 생성
        create_items(service_id, items)

        # 5. 사용자 생성
        create_users(service_id, users)

        # 6. 상호작용 생성
        create_interactions(service_id, interactions)

        # 7. 데이터 요약
        show_summary(service_id)

        # 8. 학습 시작 여부 확인
        print("\n" + "="*50)
        start_train = input("🤖 모델 학습을 시작하시겠습니까? (y/n): ")
        if start_train.lower() == 'y':
            start_training(service_id)

        print("\n✅ 완료!")

    except requests.exceptions.ConnectionError:
        print("\n❌ 서버에 연결할 수 없습니다.")
        print("   서버가 실행 중인지 확인하세요: http://localhost:8000")
    except Exception as e:
        print(f"\n❌ 오류 발생: {e}")

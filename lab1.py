






import math
import matplotlib.pyplot as plt






def count_naive(a, b, c):
    """Медленный способ: считаем a^y умножением для каждого y."""
    a = a % b
    c = c % b
    answer = 0

    for y in range(b):
        value = 1
        for j in range(y):
            value = (value * a) % b

        if value == c:
            answer += 1

    return answer


def count_fastpow(a, b, c):
    """Быстрый способ: используем встроенную функцию pow."""
    a = a % b
    c = c % b
    answer = 0

    for y in range(b):
        if pow(a, y, b) == c:
            answer += 1

    return answer


def count_iter(a, b, c):
    """Итеративный способ: каждый раз умножаем прошлый остаток на a."""
    a = a % b
    c = c % b
    answer = 0
    value = 1

    for y in range(b):
        if value == c:
            answer += 1
        value = (value * a) % b

    return answer






def make_y(b, k=500):
    """Создаём список показателей Y(b)."""
    y_list = []

    for i in range(k):
        y = (i * (b - 1)) // (k - 1)
        if y not in y_list:
            y_list.append(y)

    return y_list


def count_sp_naive(a, b, c, k=500):
    """Разреженный вариант наивного способа."""
    answer = 0
    for y in make_y(b, k):
        value = 1
        for j in range(y):
            value = (value * a) % b
        if value == c % b:
            answer += 1
    return answer


def count_sp_fastpow(a, b, c, k=500):
    """Разреженный вариант быстрого способа."""
    answer = 0
    for y in make_y(b, k):
        if pow(a, y, b) == c % b:
            answer += 1
    return answer


def count_sp_iter(a, b, c, k=500):
    """Разреженный вариант: всё равно просматриваем все y от 0 до b-1."""
    needed_y = set(make_y(b, k))
    answer = 0
    value = 1

    for y in range(b):
        if y in needed_y and value == c % b:
            answer += 1
        value = (value * a) % b

    return answer






def get_perturbations(a, b, c):
    """Шесть вариантов: изменить a, b или c на единицу."""
    result = []

    result.append(( (a - 1) % b, b, c, "a-1"))
    result.append(( (a + 1) % b, b, c, "a+1"))
    result.append((a, b, (c - 1) % b, "c-1"))
    result.append((a, b, (c + 1) % b, "c+1"))

    if b - 1 >= 2:
        new_b = b - 1
        result.append((a % new_b, new_b, c % new_b, "b-1"))

    new_b = b + 1
    result.append((a % new_b, new_b, c % new_b, "b+1"))

    return result


def sensitivity(a, b, c, a2, b2, c2):
    """Считаем чувствительность для одного изменённого набора параметров."""
    old_n = count_iter(a, b, c)
    new_n = count_iter(a2, b2, c2)

    change_parameters = max(
        abs(a2 - a) / max(abs(a), 1),
        abs(b2 - b) / max(abs(b), 1),
        abs(c2 - c) / max(abs(c), 1)
    )

    if change_parameters == 0:
        return 0

    return abs(new_n - old_n) / max(old_n, 1) / change_parameters


def kappa(a, b, c):
    """Число обусловленности — самая большая чувствительность из шести."""
    biggest = 0

    for a2, b2, c2, name in get_perturbations(a, b, c):
        s = sensitivity(a, b, c, a2, b2, c2)
        if s > biggest:
            biggest = s

    return biggest






def test_program():
    tests = [
        (2, 7, 4),
        (2, 7, 3),
        (3, 11, 1),
        (0, 7, 0),
        (0, 7, 1)
    ]

    print("\nПРОВЕРКА ТРЁХ АЛГОРИТМОВ")
    print("a  b  c | naive fastpow iter")

    for a, b, c in tests:
        n1 = count_naive(a, b, c)
        n2 = count_fastpow(a, b, c)
        n3 = count_iter(a, b, c)

        print(a, b, c, "|", n1, n2, n3)


        assert n1 == n2 == n3





clock = plt.time.perf_counter

def measure(method, a, b, c):
    start = clock()
    answer = method(a,b,c)
    return answer, clock()-start

def full_times():
    bs = [100,300,1000,3000,10000]
    times = []
    for method in [count_naive,count_fastpow,count_iter]:
        ts = []
        for b in bs:
            answer,t = measure(method,2,b,1)
            ts.append(t)
            print(method.__name__,b,answer,t)
        times.append(ts)
        plt.loglog(bs,ts,'o-',label=method.__name__)
        print('Наклон:',math.log(ts[-1]/ts[0])/math.log(bs[-1]/bs[0]))
    print('Отношение naive/iter:',times[0][-1]/times[2][-1])
    print('Оценка naive для 100000:',times[0][-1]*100,'секунд')
    plt.legend(); plt.xlabel('b'); plt.ylabel('Секунды'); plt.savefig('lab1_time.png'); plt.close()

def tables():
    points=[]; jumps=0; zeros=0
    print('a b c N | c+1 c-1 a+1 a-1 b+1 b-1')
    for b in [7,11,13,17]:
        for a in [2,3,5]:
            for c in range(b):
                n=count_iter(a,b,c)
                points.append((a,b,c))
                print(a,b,c,n,'|',count_iter(a,b,(c+1)%b),count_iter(a,b,(c-1)%b),count_iter((a+1)%b,b,c),count_iter((a-1)%b,b,c),count_iter(a%(b+1),b+1,c%(b+1)),count_iter(a%(b-1),b-1,c%(b-1)))
                if jumps<3 and n!=count_iter(a,b,(c+1)%b):
                    print('Скачок c:',(a,b,c),n,'->',count_iter(a,b,(c+1)%b)); jumps+=1
                if n==0 and zeros<3:
                    for aa,bb,cc,label in get_perturbations(a,b,c):
                        nn=count_iter(aa,bb,cc)
                        if nn>0:
                            print('Переход из нуля:',(a,b,c),(aa,bb,cc),n,nn,'S strict=inf, S reg=',sensitivity(a,b,c,aa,bb,cc)); zeros+=1; break
    chosen=points[:5]+points[-5:]
    values=[]
    for p in chosen:
        v=kappa(*p); values.append(v); print('kappa',p,'N=',count_iter(*p),v)
    print('Максимум из 10:',chosen[values.index(max(values))],max(values))

def research():

    counts={}
    for b in range(2,52):
        for a in range(b):
            row=[0]*b; value=1
            for y in range(b):
                row[value]+=1; value=value*a%b
            counts[a,b]=row
    hist=[0]*51; fractions=[]; best=-1; best_p=None; stable=None
    for b in range(2,51):
        changed=0
        for a in range(b):
            for c in range(b):
                n=counts[a,b][c]; hist[n]+=1; kap=0
                for aa,bb,cc,label in get_perturbations(a,b,c):
                    nn=counts[aa,bb][cc]
                    d=max(abs(aa-a)/max(a,1),abs(bb-b)/b,abs(cc-c)/max(c,1))
                    if d: kap=max(kap,abs(nn-n)/max(n,1)/d)
                if kap>0: changed+=1
                elif b>=3 and stable is None: stable=(a,b,c)
                if kap>best: best=kap; best_p=(a,b,c)
        fractions.append(changed/(b*b))
    print('N=0:',hist[0],'N>=2:',sum(hist[2:]),'max kappa:',best_p,best,'устойчивая:',stable)
    plt.bar(range(51),hist); plt.xlabel('N'); plt.ylabel('Количество'); plt.savefig('lab1_hist.png'); plt.close()
    plt.plot(range(2,51),fractions); plt.xlabel('b'); plt.ylabel('Доля изменившихся'); plt.savefig('lab1_fraction.png'); plt.close()

def sparse():
    for b in [1000,100000]:
        for a,c in [(2,1),(3,2),(5,0)]:
            vals=[m(a,b,c) for m in [count_sp_naive,count_sp_fastpow,count_sp_iter]]
            print('Проверка sparse',a,b,c,vals); assert vals[0]==vals[1]==vals[2]
    for method in [count_sp_naive,count_sp_fastpow,count_sp_iter]:
        base_b=100000; _,base=measure(method,2,base_b,1)
        for b in [1000,100000,10000000,10**9,10**12,10**15]:
            if method==count_sp_fastpow: estimate=base*math.log2(b)/math.log2(base_b)
            else: estimate=base*b/base_b
            if estimate>60: print(method.__name__,b,'не выполнять; оценка',estimate)
            elif estimate>15: print(method.__name__,b,'пропущен для быстрого запуска; оценка',estimate)
            else: print(method.__name__,b,measure(method,2,b,1))
    for b in [10**6,10**9,10**12]:
        a,c=2,1; n=count_sp_fastpow(a,b,c); best=0
        for aa,bb,cc,label in get_perturbations(a,b,c):
            nn=count_sp_fastpow(aa,bb,cc)
            d=max(abs(aa-a)/max(a,1),abs(bb-b)/b,abs(cc-c)/max(c,1))
            s=abs(nn-n)/max(n,1)/d if d else 0
            best=max(best,s); print('sparse',b,label,n,nn,s)
        print('kappa sparse',b,best)
    print('Контрпример к 8.3.4: a=1, N=',count_sp_fastpow(1,10**12,1))

if __name__=='__main__':
    test_program()
    full_times()
    tables()
    research()
    sparse()

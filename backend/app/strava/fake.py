"""Données du faux client Strava, au format de GET /athlete/activities."""

from datetime import datetime, timedelta, timezone

from app.strava.models import AuthResult, TokenSet

# Tracés (encoded polyline) : boucles fictives autour de Grenoble, elles ne suivent pas les routes.
BASTILLE = (
    "ctyrGca}a@{@xF[jFYhFgAdFuCjEcFxCaGdBcFjA}CbBuAhDu@vFkAdHcCtGcEhEiFbBuFXoFCqFL}Fb@gGT{Fm@_E{CeBgGGaIj"
    "@wH^{F_@mDsB}BcDyByCyC{A{DKqE`@uEb@wEAgFa@kGWoHh@sHrCcGzF}CtHm@xHb@rGz@bFXdE_@`E}@fEi@`ERlDxAtCxBnC`"
    "BrD^tFa@tHu@fIGtGtAlD~Dp@fGi@`HmArG"
)
BERGES = (
    "kzyrGou_b@pCjIrCbK~@`KaAxHuDpEuF|BaG|AuFrBoFnCiG|BkH^_I{BkHyGuF}JyDyJ{CcHoDkDaFsAqGaAyGsBoF{DoDwF_Cm"
    "GcCoGwDwGqFsHwFaJiD}JOiJdDwGrHkDfJoAdIm@tFgAjDaCtCaDlDiCvE}@vFZrFfA`Fb@tEy@lF}C~GcEtIgCdJB~HnDpFtHdD"
    "pJxBfJzB|HrC~GpC|GzAjHKlHyBrGyD`FcDzD_A~Dz@xF"
)
PAUL_MISTRAL = (
    "okxrGou_b@vBaBlCDtChClCrFtBzGzAnFtArC`Bt@tBHbCZ~BvAhBxCpA`EhAjEvAfErBnEbChFrBnGz@`HUjGeBnEqCfCsCvAuB"
    "rAkApBu@rCw@vCmAlBcBh@oBGiBG{An@yAbCgB~D_CtDyC|A{Ck@iCsDiBgGsAyGgA_GoA{EsAkEiAyEc@mFLqFt@{E|@yD^cDWs"
    "DmAaF_BwGiAqHS{Gl@}ExAyCjBqBfBqB~AiCdBoC"
)
VOIE_VERTE = (
    "ovzrGgaab@qSVePnSoQl\\gUfViXhEeYkJoXeT{XoS}[cM}`@qIkd@kOeb@y^wXuq@aJu_ApBmcAnKk}@~Kqs@zEel@Uij@cCyk@a"
    "@sk@vEqf@hMy]bPsWnL{YjEmf@Pcx@VwdAtFacApQep@p[{Q~`@hJfa@r]l^|a@r[j[pZvSjZvSrXr]pSxl@`Llx@pEzy@fD~p@t"
    "Itc@`TjZ|]fZza@zb@`]fn@pQ~u@jDdw@uB~s@iEfq@_Cpr@}@hv@mCvv@aLvm@aXtYeb@Vaf@uSwb@m[_[kR"
)
VERCORS = (
    "c{xrG_l{a@~B_h@eI_|@sI_hAdAkdAlT}q@je@mYln@eF`p@Kzn@mCno@eIfs@eFrv@bI|t@vd@vk@~_A|]roA`R`nAjNz~@vTzk"
    "@|`@j_@vj@v]jk@|d@~a@`n@dTjs@lJft@rJlt@vStx@b^xaA|_@bkA~RvlAyDz`Aub@rh@sy@hLcbA{F{|@gMmp@gEse@fFwa@b"
    "Nkd@jI_i@mDuj@}Uih@m^ie@oXif@yGwm@bG{x@zLcaAfBc`AcSgt@km@wa@i`A}P_gAmHadAoIy}@oNgz@aO{y@iE}x@pKyr@x_"
    "@qf@jk@{Xdh@yQvWgW"
)
CHARTREUSE = (
    "o}yrGoc~a@ol@h|@aq@pj@wn@rFyf@y\\q^yt@_[c{@u]yv@qb@at@sb@o{@aXklAcC{}AzSseBjg@__Bpm@unAje@i_ArT}y@dEc"
    "`AMyjA`C_pAfN}iAfYy{@x^gp@l^iq@d\\{`Ax\\wuArb@o_Bbk@aqAfq@kh@xp@pLli@x}@d_@jxAvWbwAjV`cAtY|l@t\\jc@hZnj"
    "@bQd{@dE~hAk@dkAd@nbA~Lpw@r]vt@ph@r~@hf@hpArUl_BiAvbByXvxA_g@nhAyi@f|@ge@ry@k`@p}@i`@r}@ke@xo@uk@jRc"
    "n@cOuj@qh@uc@cj@a^aRg^`Rkd@nr@"
)
CHAMROUSSE = (
    "otlrGwmzb@hGvLfDvMWlLeFzH_KnDsLdAuK`@qI~@cHlB_HlByHf@kIsAaIaEyGiFyFiD_Ge@{HzAmKpCeMxAwLo@gJqEuFiI{C}"
    "J{BwJqCaJkD}ImCoJ]yJhCaJlH}G|JgEzIqC`F{CnAgFMgIKcKdAoJtDwGjGmDpHiBrHkBrHcDlImExJkDxKi@hK~C|HbJvEvM`C"
    "|MhBfKnCxGtElExF`E`FhFlCvGv@nHNhH|@bH`DzH|FrJ"
)
VOUILLANT = (
    "wxwrG_rsa@`CcGv@cFH_FTeFpA{ExC_EzD}CjDuCrByD`AiGx@uIhBsJzD_IhGgEpHo@lHdApGvBxFfBrFbArFt@bF|AnDnD~AbG"
    "RjHGpG`@hE`C~BhFxA`HlBfGhDdDhFf@pG{@vGaBlGuAlG_A|GiAhHeCzGcFvEyHfB_JKiIoAoGkAqEAuDbB_EdD}EdDoF`BmFD}"
    "Ey@yEeAsFa@eH@oICgIaAqFqDgB{Gp@}IvC_JpDwH"
)


def _activity(id, name, sport_type, distance, total_elevation_gain, moving_time, start_date, polyline):
    return {
        "id": id,
        "name": name,
        "sport_type": sport_type,
        "distance": distance,
        "total_elevation_gain": total_elevation_gain,
        "moving_time": moving_time,
        "start_date": start_date,
        "map": {"summary_polyline": polyline},
    }


# De la plus récente à la plus ancienne. Les activités sans tracé ont un summary_polyline vide.
ACTIVITIES = [
    _activity(14052000156, "Rando en Belledonne", "Hike", 10874.7, 626.6, 9050, "2026-12-10T09:35:37Z", CHAMROUSSE),
    _activity(14051000153, "Rando en Belledonne", "Hike", 10866.4, 626.3, 10066, "2026-12-06T06:14:51Z", CHAMROUSSE),
    _activity(14050000150, "Balade du dimanche", "Hike", 8113.6, 490.4, 7999, "2026-11-28T13:13:03Z", VOUILLANT),
    _activity(14049000147, "Renforcement", "WeightTraining", 0.0, 0.0, 2700, "2026-11-22T09:47:43Z", ""),
    _activity(
        14048000144, "Villard-de-Lans par Sassenage", "Ride", 52443.4, 1110.6, 9765, "2026-11-19T11:02:06Z", VERCORS
    ),
    _activity(14047000141, "Rando en Belledonne", "Hike", 10812.6, 612.4, 10053, "2026-11-13T13:35:15Z", CHAMROUSSE),
    _activity(14046000138, "Bastille avant le boulot", "Run", 7170.8, 277.7, 2639, "2026-11-04T09:55:14Z", BASTILLE),
    _activity(14045000135, "Bastille avant le boulot", "Run", 7149.4, 302.0, 2760, "2026-10-28T06:19:59Z", BASTILLE),
    _activity(
        14044000132, "Villard-de-Lans par Sassenage", "Ride", 52113.8, 1127.1, 9832, "2026-10-23T10:18:32Z", VERCORS
    ),
    _activity(
        14043000129, "Fractionné au parc Paul-Mistral", "Run", 5402.3, 10.0, 1664, "2026-10-13T08:18:21Z", PAUL_MISTRAL
    ),
    _activity(
        14042000126, "Villard-de-Lans par Sassenage", "Ride", 52236.5, 1172.5, 9728, "2026-10-10T14:00:09Z", VERCORS
    ),
    _activity(14041000123, "Home trainer", "VirtualRide", 28000.0, 310.0, 3600, "2026-10-05T08:28:53Z", ""),
    _activity(
        14040000120, "Lacs Robert depuis Chamrousse", "Hike", 10711.1, 666.2, 9365, "2026-09-26T16:10:06Z", CHAMROUSSE
    ),
    _activity(14039000117, "Sortie longue à plat", "Run", 8959.2, 24.9, 2900, "2026-09-22T16:55:51Z", BERGES),
    _activity(
        14038000114, "Villard-de-Lans par Sassenage", "Ride", 52120.3, 1111.4, 9571, "2026-09-16T13:52:49Z", VERCORS
    ),
    _activity(
        14037000111, "Voie verte jusqu'à Pontcharra", "Ride", 37824.4, 87.9, 4680, "2026-09-11T15:40:00Z", VOIE_VERTE
    ),
    _activity(14036000108, "Montée à la Bastille", "Run", 7099.0, 281.2, 3075, "2026-09-02T13:15:46Z", BASTILLE),
    _activity(14035000105, "Balade du dimanche", "Hike", 8126.0, 497.2, 8403, "2026-08-30T16:35:59Z", VOUILLANT),
    _activity(14034000102, "Désert de Jean-Jacques", "Hike", 8116.5, 481.3, 8064, "2026-08-25T09:59:56Z", VOUILLANT),
    _activity(14033000099, "Piscine Jean-Bron", "Swim", 1800.0, 0.0, 2400, "2026-08-16T09:59:43Z", ""),
    _activity(14032000096, "Désert de Jean-Jacques", "Hike", 8048.0, 468.0, 8903, "2026-08-07T17:23:00Z", VOUILLANT),
    _activity(
        14031000093, "Voie verte jusqu'à Pontcharra", "Ride", 37745.1, 91.5, 5373, "2026-08-01T07:00:12Z", VOIE_VERTE
    ),
    _activity(
        14030000090, "Voie verte jusqu'à Pontcharra", "Ride", 37978.0, 91.7, 5281, "2026-07-23T14:10:33Z", VOIE_VERTE
    ),
    _activity(
        14029000087, "Villard-de-Lans par Sassenage", "Ride", 52613.9, 1185.2, 9373, "2026-07-17T17:29:22Z", VERCORS
    ),
    _activity(
        14028000084, "Villard-de-Lans par Sassenage", "Ride", 52577.8, 1134.6, 8643, "2026-07-14T11:54:23Z", VERCORS
    ),
    _activity(14027000081, "Bastille avant le boulot", "Run", 7208.4, 291.1, 2629, "2026-07-07T16:16:28Z", BASTILLE),
    _activity(14026000078, "Bastille avant le boulot", "Run", 7214.5, 286.1, 2632, "2026-06-27T11:04:39Z", BASTILLE),
    _activity(14025000075, "Étirements", "Yoga", 0.0, 0.0, 1800, "2026-06-22T06:33:56Z", ""),
    _activity(
        14024000072, "Fractionné au parc Paul-Mistral", "Run", 5314.3, 9.6, 1613, "2026-06-13T10:11:37Z", PAUL_MISTRAL
    ),
    _activity(14023000069, "Porte et Cucheron", "Ride", 59746.0, 1461.8, 9947, "2026-06-06T15:48:04Z", CHARTREUSE),
    _activity(14022000066, "Footing de récup", "Run", 5316.9, 10.1, 1598, "2026-05-29T13:49:03Z", PAUL_MISTRAL),
    _activity(14021000063, "Boucle du Vercors", "Ride", 51699.6, 1181.7, 9226, "2026-05-24T10:29:49Z", VERCORS),
    _activity(14020000060, "Rando en Belledonne", "Hike", 10832.8, 619.4, 10905, "2026-05-14T13:19:54Z", CHAMROUSSE),
    _activity(14019000057, "Bastille avant le boulot", "Run", 7101.5, 280.1, 2811, "2026-05-07T11:45:39Z", BASTILLE),
    _activity(14018000054, "Rando en Belledonne", "Hike", 10753.0, 670.2, 8912, "2026-04-28T15:21:13Z", CHAMROUSSE),
    _activity(14017000051, "Porte et Cucheron", "Ride", 59797.4, 1405.1, 10275, "2026-04-24T10:34:43Z", CHARTREUSE),
    _activity(14016000048, "Home trainer (pluie)", "VirtualRide", 21500.0, 180.0, 2700, "2026-04-21T12:18:21Z", ""),
    _activity(14015000045, "Montée à la Bastille", "Run", 7131.8, 276.1, 2942, "2026-04-11T15:15:31Z", BASTILLE),
    _activity(
        14014000042, "Fractionné au parc Paul-Mistral", "Run", 5371.3, 10.4, 1695, "2026-04-08T17:48:11Z", PAUL_MISTRAL
    ),
    _activity(14013000039, "Cols de Chartreuse", "Ride", 59405.1, 1405.1, 10177, "2026-04-01T07:43:42Z", CHARTREUSE),
    _activity(14012000036, "Porte et Cucheron", "Ride", 58929.4, 1477.5, 10379, "2026-03-23T08:09:30Z", CHARTREUSE),
    _activity(
        14011000033, "Footing sur les berges de l'Isère", "Run", 8969.5, 25.5, 2829, "2026-03-13T14:02:41Z", BERGES
    ),
    _activity(14010000030, "Désert de Jean-Jacques", "Hike", 8010.7, 464.9, 7771, "2026-03-04T17:58:28Z", VOUILLANT),
    _activity(14009000027, "Désert de Jean-Jacques", "Hike", 8082.5, 482.2, 8063, "2026-02-28T16:19:26Z", VOUILLANT),
    _activity(14008000024, "Désert de Jean-Jacques", "Hike", 8114.9, 482.7, 8101, "2026-02-19T09:47:24Z", VOUILLANT),
    _activity(14007000021, "Tapis de course", "Run", 7200.0, 0.0, 2520, "2026-02-15T06:11:23Z", ""),
    _activity(14006000018, "Footing de récup", "Run", 5404.2, 10.1, 1840, "2026-02-09T12:58:41Z", PAUL_MISTRAL),
    _activity(14005000015, "Désert de Jean-Jacques", "Hike", 8037.8, 467.6, 7813, "2026-02-01T13:04:36Z", VOUILLANT),
    _activity(
        14004000012, "Villard-de-Lans par Sassenage", "Ride", 52184.7, 1112.2, 8355, "2026-01-24T11:26:23Z", VERCORS
    ),
    _activity(
        14003000009, "Voie verte jusqu'à Pontcharra", "Ride", 37463.4, 86.3, 5399, "2026-01-15T10:54:14Z", VOIE_VERTE
    ),
    _activity(14002000006, "Porte et Cucheron", "Ride", 59341.0, 1500.7, 9866, "2026-01-08T12:27:57Z", CHARTREUSE),
    _activity(14001000003, "Footing de récup", "Run", 5371.3, 9.7, 1606, "2026-01-04T17:42:55Z", PAUL_MISTRAL),
]


# Faux athlète et faux jetons : aucune valeur ne vient de Strava.
FAKE_ATHLETE_ID = 12345678
FAKE_FIRSTNAME = "Camille"


def make_tokens(generation=1, expires_in=timedelta(hours=6)) -> TokenSet:
    """Jetons factices. `generation` les fait changer à chaque rafraîchissement, comme chez Strava.

    Un `expires_in` négatif donne des jetons déjà expirés.
    """
    return TokenSet(
        access_token=f"fake-access-{generation}",
        refresh_token=f"fake-refresh-{generation}",
        expires_at=datetime.now(timezone.utc) + expires_in,
    )


class FakeStravaClient:
    def exchange_code(self, code) -> AuthResult:
        return AuthResult(make_tokens(), FAKE_ATHLETE_ID, FAKE_FIRSTNAME)

    def refresh(self, refresh_token) -> TokenSet:
        return make_tokens(generation=2)

    def list_activities(self, access_token, page, per_page, after=None) -> list[dict]:
        def activityStartedAfter(a, limit):
            return datetime.fromisoformat(a["start_date"]) > limit

        activities = ACTIVITIES
        if after is not None:
            activities = [a for a in activities if activityStartedAfter(a, after)]
            activities.reverse()
        start = (page - 1) * per_page
        return activities[start : start + per_page]

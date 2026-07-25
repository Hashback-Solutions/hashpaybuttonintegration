# Android — Pay Button

A native "Pay" button. On tap, the app asks HashPay for a payment link, then
opens it in a **Chrome Custom Tab**. After paying, the customer is returned to
the app via a deep link; you confirm the payment from your **webhook**.

```
[ Pay KES 499 ]  ─tap─▶  POST /link/mobile  ─▶  open link in Custom Tab
                                                    │ customer pays
                                                    ▼
                                     redirect: myapp://paid?ref=...  (back to app)
```

The two source files here (`HashPay.kt`, `PayButton.kt`) are the only pieces
specific to HashPay — drop them into your app and wire the button.

## Dependencies (`build.gradle`)

```gradle
implementation "androidx.browser:browser:1.8.0"
implementation "com.squareup.retrofit2:retrofit:2.11.0"
implementation "com.squareup.retrofit2:converter-gson:2.11.0"
implementation "org.jetbrains.kotlinx:kotlinx-coroutines-android:1.8.1"
```

## Manifest

```xml
<uses-permission android:name="android.permission.INTERNET"/>

<!-- Catches the return deep link (redirect_url = myapp://paid?ref=...) -->
<activity android:name=".PaidActivity" android:exported="true">
  <intent-filter>
    <action android:name="android.intent.action.VIEW"/>
    <category android:name="android.intent.category.DEFAULT"/>
    <category android:name="android.intent.category.BROWSABLE"/>
    <data android:scheme="myapp" android:host="paid"/>
  </intent-filter>
</activity>
```

## Use it

```kotlin
// From a "Pay" button's onClick, inside a lifecycleScope/viewModelScope:
lifecycleScope.launch {
    PayButton.pay(
        context   = this@CheckoutActivity,
        accountId = "HP945692",       // your PUBLIC account id
        amount    = 499,
        reference = "pro_${userId}",  // your order/subscription id
        title     = "Acme Cloud Pro",
    )
}
```

## Confirm server-side

The deep-link return is only UX. Activate the plan from your **webhook**
(see [`../webhook/`](../webhook/)); in `PaidActivity`, just ask your backend
whether the reference is confirmed and show the result.

No secret key ships in the app — only the public `account_id`.

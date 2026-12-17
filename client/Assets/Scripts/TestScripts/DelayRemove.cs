using UnityEngine;

public class DelayRemove : MonoBehaviour
{
    private void OnEnable()
    {
        Invoke("RemoveMe", 2f);
    }

    private void RemoveMe()
    {
        PoolManager.Instance.PushObj(this.gameObject);
    }
}
